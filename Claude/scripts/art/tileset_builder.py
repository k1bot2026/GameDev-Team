"""
tileset_builder.py - Tileset Generator

Create individual tiles, assemble tilesets, generate auto-tile masks,
handle terrain transitions, add noise/variation, and export in
Godot-compatible formats.

Supports:
- Individual tile creation with drawing helpers
- Tileset image assembly from tile definitions
- Auto-tile: 47-tile blob, 16-tile simplified, and 4-tile minimal
- Terrain transition tiles (half-and-half blending)
- Noise and variation overlays
- Godot .tres resource export for TileSet

Requirements: Pillow, pixel_artist.py
"""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass, field
from enum import IntFlag
from pathlib import Path
from typing import Optional, Sequence, Union

from PIL import Image

from pixel_artist import (
    Color,
    TRANSPARENT,
    BLACK,
    WHITE,
    composite,
    create_image,
    darken,
    draw_filled_rect,
    draw_rect,
    lighten,
    put_pixel,
    get_pixel,
    rgba,
    rgb,
    save_png,
    scale_nearest,
    stamp,
)


# ===================================================================
# Tile data structures
# ===================================================================

@dataclass
class TileDef:
    """Definition for a single tile.

    Args:
        name: Human-readable identifier.
        image: The RGBA tile image (tile_size x tile_size).
        tile_id: Integer id for tileset indexing.
        tags: Metadata tags (e.g., 'solid', 'platform', 'decoration').
    """
    name: str
    image: Image.Image
    tile_id: int = 0
    tags: list[str] = field(default_factory=list)
    collision: bool = False
    navigation: bool = True


@dataclass
class TilesetConfig:
    """Configuration for a tileset."""
    tile_size: int = 16
    columns: int = 16
    margin: int = 0
    separation: int = 0
    name: str = "tileset"


# ===================================================================
# Auto-tile bitmask definitions
# ===================================================================

class AutoTileEdge(IntFlag):
    """Bitmask flags for the 8 neighbors of a tile (3x3 neighborhood)."""
    NONE = 0
    TOP_LEFT = 1
    TOP = 2
    TOP_RIGHT = 4
    LEFT = 8
    RIGHT = 16
    BOTTOM_LEFT = 32
    BOTTOM = 64
    BOTTOM_RIGHT = 128


# Minimal 4-tile set (inner, top-edge, side-edge, corner)
AUTOTILE_4_MASKS = {
    "inner": AutoTileEdge.TOP | AutoTileEdge.BOTTOM | AutoTileEdge.LEFT | AutoTileEdge.RIGHT,
    "top_edge": AutoTileEdge.BOTTOM | AutoTileEdge.LEFT | AutoTileEdge.RIGHT,
    "side_edge": AutoTileEdge.TOP | AutoTileEdge.BOTTOM | AutoTileEdge.RIGHT,
    "corner": AutoTileEdge.BOTTOM | AutoTileEdge.RIGHT,
}

# Simplified 16-tile set (4-bit: top, right, bottom, left)
AUTOTILE_16_NAMES = [
    "isolated", "top", "right", "top_right",
    "bottom", "top_bottom", "right_bottom", "top_right_bottom",
    "left", "top_left", "right_left", "top_right_left",
    "bottom_left", "top_bottom_left", "right_bottom_left", "all_sides",
]


# ===================================================================
# Tile creation helpers
# ===================================================================

def create_solid_tile(
    size: int, color: Color, border_color: Optional[Color] = None,
) -> Image.Image:
    """Create a solid-colored tile, optionally with a 1px border."""
    img = create_image(size, size, color)
    if border_color:
        draw_rect(img, 0, 0, size, size, border_color)
    return img


def create_grass_tile(
    size: int,
    base_color: Color = rgb(80, 140, 50),
    top_color: Color = rgb(100, 170, 60),
    dirt_color: Color = rgb(130, 100, 60),
    seed: Optional[int] = None,
) -> Image.Image:
    """Create a stylized grass-on-dirt tile.

    Top portion is grass, bottom is dirt, with irregular grass border.
    """
    rng = random.Random(seed)
    img = create_image(size, size, dirt_color)
    # Grass top half with irregular border
    grass_line = size // 3
    for x in range(size):
        variation = rng.randint(-1, 1)
        grass_bottom = grass_line + variation
        for y in range(grass_bottom):
            put_pixel(img, x, y, base_color)
        # Top edge highlight
        if rng.random() < 0.6:
            put_pixel(img, x, 0, top_color)
        # Grass blade tips
        if rng.random() < 0.3:
            put_pixel(img, x, grass_bottom, base_color)
    return img


def create_stone_tile(
    size: int,
    base_color: Color = rgb(120, 120, 130),
    highlight: Color = rgb(150, 150, 160),
    shadow: Color = rgb(90, 90, 100),
    seed: Optional[int] = None,
) -> Image.Image:
    """Create a stone/brick tile with mortar lines and slight variation."""
    rng = random.Random(seed)
    img = create_image(size, size, base_color)

    # Add subtle noise
    pixels = img.load()
    for y in range(size):
        for x in range(size):
            offset = rng.randint(-8, 8)
            r, g, b, a = base_color
            pixels[x, y] = rgba(
                max(0, min(255, r + offset)),
                max(0, min(255, g + offset)),
                max(0, min(255, b + offset)),
                a,
            )

    # Mortar lines (horizontal at half, vertical at quarter and 3/4)
    mortar = darken(base_color, 0.25)
    half = size // 2
    qtr = size // 4
    for x in range(size):
        put_pixel(img, x, half, mortar)
    # Vertical joints offset per row
    for y in range(0, half):
        put_pixel(img, qtr, y, mortar)
        put_pixel(img, qtr + half, y, mortar)
    for y in range(half + 1, size):
        put_pixel(img, half, y, mortar)

    # Highlight on top-left edges of bricks
    for x in range(1, size):
        if get_pixel(img, x, 0)[0:3] != mortar[0:3]:
            put_pixel(img, x, 0, highlight)
    for x in range(1, size):
        if get_pixel(img, x, half + 1) != mortar:
            put_pixel(img, x, half + 1, highlight)

    return img


def create_water_tile(
    size: int,
    base_color: Color = rgb(50, 100, 180),
    highlight_color: Color = rgb(100, 160, 220),
    frame: int = 0,
    seed: Optional[int] = None,
) -> Image.Image:
    """Create an animated water tile frame.

    *frame* shifts the wave pattern to create animation over multiple calls.
    """
    rng = random.Random(seed)
    img = create_image(size, size, base_color)
    # Wave highlights
    for y in range(size):
        wave_x = int(math.sin((y + frame * 2) * 0.5) * 2 + size // 2)
        for dx in range(-1, 2):
            px = (wave_x + dx) % size
            put_pixel(img, px, y, highlight_color)
    # Sparkle
    for _ in range(size // 4):
        sx = rng.randint(0, size - 1)
        sy = rng.randint(0, size - 1)
        put_pixel(img, sx, sy, lighten(highlight_color, 0.3))
    return img


# ===================================================================
# Auto-tile generation
# ===================================================================

def generate_autotile_16(
    inner_tile: Image.Image,
    edge_style: str = "darken",
    edge_color: Optional[Color] = None,
    edge_amount: float = 0.3,
) -> list[Image.Image]:
    """Generate a simplified 16-tile auto-tile set from a single inner tile.

    Uses 4-bit neighbor mask (top, right, bottom, left) to create 16 variants.
    Missing neighbors get an edge treatment (darkened, colored, or transparent).

    Returns:
        List of 16 tile images indexed by bitmask (0-15).
    """
    size = inner_tile.width
    tiles: list[Image.Image] = []

    for mask in range(16):
        has_top = bool(mask & 1)
        has_right = bool(mask & 2)
        has_bottom = bool(mask & 4)
        has_left = bool(mask & 8)

        tile = inner_tile.copy()

        # Apply edge effects where neighbors are absent
        if not has_top:
            _apply_edge(tile, "top", size, edge_style, edge_color, edge_amount)
        if not has_bottom:
            _apply_edge(tile, "bottom", size, edge_style, edge_color, edge_amount)
        if not has_left:
            _apply_edge(tile, "left", size, edge_style, edge_color, edge_amount)
        if not has_right:
            _apply_edge(tile, "right", size, edge_style, edge_color, edge_amount)

        tiles.append(tile)

    return tiles


def _apply_edge(
    img: Image.Image, side: str, size: int,
    style: str, color: Optional[Color], amount: float,
) -> None:
    """Apply an edge treatment to one side of a tile."""
    edge_width = max(1, size // 8)
    px = img.load()

    if side == "top":
        coords = [(x, y) for y in range(edge_width) for x in range(size)]
    elif side == "bottom":
        coords = [(x, y) for y in range(size - edge_width, size) for x in range(size)]
    elif side == "left":
        coords = [(x, y) for x in range(edge_width) for y in range(size)]
    elif side == "right":
        coords = [(x, y) for x in range(size - edge_width, size) for y in range(size)]
    else:
        return

    for x, y in coords:
        r, g, b, a = px[x, y]
        if a == 0:
            continue
        if style == "darken":
            px[x, y] = darken((r, g, b, a), amount)
        elif style == "lighten":
            px[x, y] = lighten((r, g, b, a), amount)
        elif style == "color" and color:
            px[x, y] = color
        elif style == "transparent":
            px[x, y] = TRANSPARENT


def generate_autotile_47(
    base_tile: Image.Image,
    edge_color: Color = rgb(34, 32, 52),
) -> list[Image.Image]:
    """Generate a 47-tile blob auto-tile set.

    This creates tiles for all meaningful combinations of the 8-neighbor
    bitmask (the full 256 possibilities reduce to 47 unique visual tiles
    when corner neighbors are only relevant if both adjacent edges are present).

    For each unique configuration, edge pixels are added where neighbors
    are absent.

    Returns:
        List of 47 tile images with associated bitmask values.
    """
    size = base_tile.width
    half = size // 2

    # Pre-compute the 47 unique masks
    unique_masks = _compute_47_blob_masks()
    tiles: list[Image.Image] = []

    for mask in unique_masks:
        tile = base_tile.copy()
        px = tile.load()
        # Determine which edges are exposed
        top = not (mask & AutoTileEdge.TOP)
        bottom = not (mask & AutoTileEdge.BOTTOM)
        left = not (mask & AutoTileEdge.LEFT)
        right = not (mask & AutoTileEdge.RIGHT)
        tl = not (mask & AutoTileEdge.TOP_LEFT)
        tr = not (mask & AutoTileEdge.TOP_RIGHT)
        bl = not (mask & AutoTileEdge.BOTTOM_LEFT)
        br = not (mask & AutoTileEdge.BOTTOM_RIGHT)

        # Edge pixels
        if top:
            for x in range(size):
                px[x, 0] = edge_color
        if bottom:
            for x in range(size):
                px[x, size - 1] = edge_color
        if left:
            for y in range(size):
                px[0, y] = edge_color
        if right:
            for y in range(size):
                px[size - 1, y] = edge_color

        # Inner corners (only when both adjacent edges ARE present)
        if not top and not left and tl:
            px[0, 0] = edge_color
            if size > 2:
                px[1, 0] = edge_color
                px[0, 1] = edge_color
        if not top and not right and tr:
            px[size - 1, 0] = edge_color
            if size > 2:
                px[size - 2, 0] = edge_color
                px[size - 1, 1] = edge_color
        if not bottom and not left and bl:
            px[0, size - 1] = edge_color
            if size > 2:
                px[1, size - 1] = edge_color
                px[0, size - 2] = edge_color
        if not bottom and not right and br:
            px[size - 1, size - 1] = edge_color
            if size > 2:
                px[size - 2, size - 1] = edge_color
                px[size - 1, size - 2] = edge_color

        tiles.append(tile)

    return tiles


def _compute_47_blob_masks() -> list[int]:
    """Compute the 47 unique blob-tile bitmask values.

    Corner bits are only meaningful when both adjacent edge bits are set.
    This reduces 256 to 47 unique visual configurations.
    """
    seen: set[int] = set()
    masks: list[int] = []

    for raw in range(256):
        # Normalize: clear corner bits if adjacent edges are absent
        normalized = raw
        top = bool(raw & AutoTileEdge.TOP)
        bottom = bool(raw & AutoTileEdge.BOTTOM)
        left = bool(raw & AutoTileEdge.LEFT)
        right = bool(raw & AutoTileEdge.RIGHT)

        if not (top and left):
            normalized &= ~AutoTileEdge.TOP_LEFT
        if not (top and right):
            normalized &= ~AutoTileEdge.TOP_RIGHT
        if not (bottom and left):
            normalized &= ~AutoTileEdge.BOTTOM_LEFT
        if not (bottom and right):
            normalized &= ~AutoTileEdge.BOTTOM_RIGHT

        if normalized not in seen:
            seen.add(normalized)
            masks.append(normalized)

    return sorted(masks)


# ===================================================================
# Terrain transitions
# ===================================================================

def create_transition_tile(
    tile_a: Image.Image,
    tile_b: Image.Image,
    direction: str = "horizontal",
    blend_width: int = 2,
    seed: Optional[int] = None,
) -> Image.Image:
    """Create a transition tile blending two terrain types.

    Args:
        tile_a: First terrain tile.
        tile_b: Second terrain tile.
        direction: 'horizontal' (A left, B right), 'vertical' (A top, B bottom),
                   or 'diagonal'.
        blend_width: Width of the blending zone in pixels.
        seed: Random seed for dithered blending.

    Returns:
        Blended transition tile.
    """
    if tile_a.size != tile_b.size:
        raise ValueError("Tiles must be the same size")

    rng = random.Random(seed)
    size = tile_a.width
    result = create_image(size, size)
    px_a = tile_a.load()
    px_b = tile_b.load()
    px_r = result.load()

    mid = size // 2

    for y in range(size):
        for x in range(size):
            if direction == "horizontal":
                dist = x - mid
            elif direction == "vertical":
                dist = y - mid
            else:  # diagonal
                dist = (x + y) / 2 - mid

            if abs(dist) > blend_width:
                px_r[x, y] = px_a[x, y] if dist < 0 else px_b[x, y]
            else:
                # In the blend zone, use random dithering
                t = (dist + blend_width) / (2 * blend_width)
                if rng.random() < t:
                    px_r[x, y] = px_b[x, y]
                else:
                    px_r[x, y] = px_a[x, y]

    return result


# ===================================================================
# Noise and variation
# ===================================================================

def add_tile_noise(
    tile: Image.Image,
    intensity: int = 8,
    seed: Optional[int] = None,
) -> Image.Image:
    """Add random per-pixel noise to a tile for visual variation.

    *intensity* is the maximum +/- offset per channel.
    """
    rng = random.Random(seed)
    result = tile.copy()
    px = result.load()
    for y in range(result.height):
        for x in range(result.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            offset = rng.randint(-intensity, intensity)
            px[x, y] = rgba(
                max(0, min(255, r + offset)),
                max(0, min(255, g + offset)),
                max(0, min(255, b + offset)),
                a,
            )
    return result


def create_tile_variations(
    base_tile: Image.Image, count: int = 4, noise_intensity: int = 6,
    seed: Optional[int] = None,
) -> list[Image.Image]:
    """Create multiple visual variations of a tile by adding noise.

    Each variation uses a different random seed.
    """
    rng = random.Random(seed)
    return [
        add_tile_noise(base_tile, noise_intensity, seed=rng.randint(0, 2**31))
        for _ in range(count)
    ]


# ===================================================================
# Tileset assembly and export
# ===================================================================

def assemble_tileset(
    tiles: Sequence[TileDef],
    config: Optional[TilesetConfig] = None,
) -> Image.Image:
    """Assemble individual tiles into a single tileset image.

    Tiles are placed in a grid according to *config*.
    """
    cfg = config or TilesetConfig()
    n = len(tiles)
    cols = cfg.columns
    rows = math.ceil(n / cols)

    ts = cfg.tile_size
    margin = cfg.margin
    sep = cfg.separation

    sheet_w = 2 * margin + cols * ts + (cols - 1) * sep
    sheet_h = 2 * margin + rows * ts + (rows - 1) * sep
    sheet = create_image(sheet_w, sheet_h)

    for i, tdef in enumerate(tiles):
        col = i % cols
        row = i // cols
        x = margin + col * (ts + sep)
        y = margin + row * (ts + sep)
        tile_img = tdef.image
        if tile_img.size != (ts, ts):
            tile_img = tile_img.resize((ts, ts), Image.NEAREST)
        stamp(sheet, tile_img, x, y)

    return sheet


def export_tileset_godot(
    tiles: Sequence[TileDef],
    tileset_image_path: Path,
    config: Optional[TilesetConfig] = None,
) -> tuple[Path, Path]:
    """Export tileset image and a Godot-compatible .tres TileSet resource.

    Args:
        tiles: Tile definitions.
        tileset_image_path: Where to save the PNG.
        config: Tileset configuration.

    Returns:
        Tuple of (PNG path, .tres path).
    """
    cfg = config or TilesetConfig()
    sheet = assemble_tileset(tiles, cfg)
    png_path = save_png(sheet, tileset_image_path)

    # Generate .tres resource file
    tres_path = tileset_image_path.with_suffix(".tres")
    ts = cfg.tile_size
    cols = cfg.columns

    # Build Godot TileSet resource
    res_lines = [
        '[gd_resource type="TileSet" format=3]',
        '',
        f'[ext_resource type="Texture2D" path="res://{png_path.name}" id="1"]',
        '',
        '[resource]',
        f'tile_size = Vector2i({ts}, {ts})',
    ]

    # Add tile source
    res_lines.extend([
        '',
        '[sub_resource type="TileSetAtlasSource" id="1"]',
        'resource_name = "atlas"',
        'texture = ExtResource("1")',
        f'texture_region_size = Vector2i({ts}, {ts})',
    ])

    # Define individual tiles
    for i, tdef in enumerate(tiles):
        col = i % cols
        row = i // cols
        res_lines.append(f'{col}:{row}/0 = 0')
        if tdef.collision:
            # Mark physics layer
            res_lines.append(f'{col}:{row}/0/physics_layer_0/polygon_0/points = '
                             f'PackedVector2Array(0, 0, {ts}, 0, {ts}, {ts}, 0, {ts})')

    tres_path.write_text("\n".join(res_lines) + "\n", encoding="utf-8")
    return png_path, tres_path


def export_tileset_json(
    tiles: Sequence[TileDef],
    path: Path,
    config: Optional[TilesetConfig] = None,
) -> Path:
    """Export tileset metadata as JSON (useful for custom engines)."""
    cfg = config or TilesetConfig()
    meta = {
        "name": cfg.name,
        "tile_size": cfg.tile_size,
        "columns": cfg.columns,
        "margin": cfg.margin,
        "separation": cfg.separation,
        "tile_count": len(tiles),
        "tiles": [
            {
                "id": t.tile_id,
                "name": t.name,
                "tags": t.tags,
                "collision": t.collision,
                "column": i % cfg.columns,
                "row": i // cfg.columns,
            }
            for i, t in enumerate(tiles)
        ],
    }
    json_path = path.with_suffix(".json")
    json_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return json_path


# ===================================================================
# Demo
# ===================================================================

if __name__ == "__main__":
    print("tileset_builder.py - Tileset Generator")
    print("=" * 50)

    out_dir = Path(__file__).parent / "output"
    tile_size = 16

    # Create some tiles
    grass = create_grass_tile(tile_size, seed=42)
    stone = create_stone_tile(tile_size, seed=42)
    water = create_water_tile(tile_size, seed=42)
    solid_brown = create_solid_tile(tile_size, rgb(130, 100, 60))

    # Create variations
    grass_vars = create_tile_variations(grass, count=3, seed=100)
    stone_vars = create_tile_variations(stone, count=3, seed=200)

    # Terrain transitions
    grass_stone = create_transition_tile(grass, stone, "horizontal", seed=42)
    grass_water = create_transition_tile(grass, water, "vertical", seed=42)

    # Assemble tile definitions
    tile_defs = [
        TileDef("grass", grass, 0, ["ground", "walkable"]),
        TileDef("grass_v1", grass_vars[0], 1, ["ground", "walkable"]),
        TileDef("grass_v2", grass_vars[1], 2, ["ground", "walkable"]),
        TileDef("stone", stone, 3, ["ground", "solid"], collision=True),
        TileDef("stone_v1", stone_vars[0], 4, ["ground", "solid"], collision=True),
        TileDef("stone_v2", stone_vars[1], 5, ["ground", "solid"], collision=True),
        TileDef("water", water, 6, ["liquid"], navigation=False),
        TileDef("dirt", solid_brown, 7, ["ground"]),
        TileDef("grass_stone_t", grass_stone, 8, ["transition"]),
        TileDef("grass_water_t", grass_water, 9, ["transition"]),
    ]

    config = TilesetConfig(tile_size=tile_size, columns=4, name="demo_tileset")
    sheet = assemble_tileset(tile_defs, config)
    save_png(sheet, out_dir / "tileset_demo.png")
    save_png(scale_nearest(sheet, 4), out_dir / "tileset_demo_4x.png")

    # Export Godot resource
    png_p, tres_p = export_tileset_godot(tile_defs, out_dir / "tileset_godot.png", config)
    print(f"Godot tileset: {png_p}, {tres_p}")

    # Export JSON metadata
    json_p = export_tileset_json(tile_defs, out_dir / "tileset_demo.json", config)
    print(f"JSON metadata: {json_p}")

    # Auto-tile demo (16-tile)
    auto_tiles = generate_autotile_16(grass)
    auto_defs = [
        TileDef(AUTOTILE_16_NAMES[i], t, i) for i, t in enumerate(auto_tiles)
    ]
    auto_config = TilesetConfig(tile_size=tile_size, columns=4, name="autotile_16")
    auto_sheet = assemble_tileset(auto_defs, auto_config)
    save_png(auto_sheet, out_dir / "autotile_16.png")
    save_png(scale_nearest(auto_sheet, 4), out_dir / "autotile_16_4x.png")

    # Auto-tile 47 demo
    auto47 = generate_autotile_47(grass)
    auto47_defs = [TileDef(f"blob_{i}", t, i) for i, t in enumerate(auto47)]
    auto47_config = TilesetConfig(tile_size=tile_size, columns=8, name="autotile_47")
    auto47_sheet = assemble_tileset(auto47_defs, auto47_config)
    save_png(auto47_sheet, out_dir / "autotile_47.png")
    save_png(scale_nearest(auto47_sheet, 4), out_dir / "autotile_47_4x.png")

    print(f"\nAll tileset outputs saved to {out_dir}")
