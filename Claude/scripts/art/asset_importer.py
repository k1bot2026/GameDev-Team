"""
asset_importer.py - Godot Import Helper

Generate Godot-compatible import configuration for pixel art assets:
- .import files with correct settings:
  - Texture filter: Nearest (critical for pixel art)
  - Compression: Lossless
  - Mipmaps: disabled
  - Fix alpha border
- SpriteFrames resource (.tres) for animated sprites
- Import presets for batch configuration
- Batch import function for entire directories

Targets Godot 4.x resource format.

Requirements: Pillow, pixel_artist.py
"""

from __future__ import annotations

import json
import math
import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Sequence, Union

from PIL import Image

from pixel_artist import (
    Color,
    create_image,
    save_png,
)


# ===================================================================
# Import settings
# ===================================================================

@dataclass
class GodotImportSettings:
    """Settings for Godot texture import.

    Defaults are optimized for pixel art:
    - Nearest-neighbor filtering (no smoothing)
    - Lossless compression
    - No mipmaps (not needed for 2D pixel art)
    - Fix alpha border (prevents dark edges on transparent sprites)
    """
    # Texture settings
    filter_mode: str = "nearest"     # "nearest" or "linear"
    compress_mode: int = 0           # 0=Lossless, 1=Lossy, 2=VRAM, 3=Uncompressed
    mipmaps: bool = False
    fix_alpha_border: bool = True
    premult_alpha: bool = False
    # Import type
    detect_3d: bool = False          # Don't attempt 3D texture detection
    svg_scale: float = 1.0
    # Process settings
    size_limit: int = 0              # 0 = no limit
    hdr_as_srgb: bool = False
    normal_map_invert_y: bool = False


@dataclass
class SpriteFramesDef:
    """Definition for a Godot SpriteFrames resource.

    Args:
        name: Animation name (e.g., "walk", "idle", "attack").
        texture_path: Path to the sprite sheet PNG (relative to Godot project).
        frame_width: Width of each frame.
        frame_height: Height of each frame.
        frame_count: Total number of frames.
        columns: Number of columns in the sprite sheet.
        fps: Animation speed in frames per second.
        loop: Whether the animation loops.
    """
    name: str
    texture_path: str
    frame_width: int
    frame_height: int
    frame_count: int
    columns: int
    fps: float = 10.0
    loop: bool = True


@dataclass
class AnimationDef:
    """A single animation within a SpriteFrames resource."""
    name: str
    frames: list[int]  # Frame indices
    fps: float = 10.0
    loop: bool = True


# ===================================================================
# .import file generation
# ===================================================================

def generate_import_file(
    image_path: Union[str, Path],
    settings: Optional[GodotImportSettings] = None,
    godot_res_path: Optional[str] = None,
) -> str:
    """Generate the contents of a Godot .import file for a texture.

    Args:
        image_path: Path to the PNG file.
        settings: Import settings (defaults to pixel-art-optimized).
        godot_res_path: Godot resource path (e.g., "res://assets/player.png").
                        If None, auto-generates from filename.

    Returns:
        String content of the .import file.
    """
    s = settings or GodotImportSettings()
    p = Path(image_path)
    filename = p.name

    if godot_res_path is None:
        godot_res_path = f"res://{filename}"

    # Generate a deterministic UID from the path
    uid = _generate_uid(godot_res_path)

    # Build the .import file content
    lines = [
        "[remap]",
        "",
        f'importer="texture"',
        f'type="CompressedTexture2D"',
        f'uid="uid://{uid}"',
        f'path="res://.godot/imported/{p.stem}.ctex"',
        "",
        "[deps]",
        "",
        f'source_file="{godot_res_path}"',
        f'dest_files=["res://.godot/imported/{p.stem}.ctex"]',
        "",
        "[params]",
        "",
        f"compress/mode={s.compress_mode}",
        f"compress/high_quality=false",
        f"compress/lossy_quality=0.7",
        f"compress/hdr_compression=1",
        f"compress/normal_map=0",
        f"compress/channel_pack=0",
        f"mipmaps/generate={str(s.mipmaps).lower()}",
        f"mipmaps/limit=-1",
        f"roughness/mode=0",
        f'roughness/src_normal=""',
        f"process/fix_alpha_border={str(s.fix_alpha_border).lower()}",
        f"process/premult_alpha={str(s.premult_alpha).lower()}",
        f"process/normal_map_invert_y={str(s.normal_map_invert_y).lower()}",
        f"process/hdr_as_srgb={str(s.hdr_as_srgb).lower()}",
        f"process/hdr_clamp_exposure=false",
        f"process/size_limit={s.size_limit}",
        f"detect_3d/{str(s.detect_3d).lower()}=false" if not s.detect_3d else f"detect_3d/compress_to=0",
    ]

    return "\n".join(lines) + "\n"


def write_import_file(
    image_path: Union[str, Path],
    settings: Optional[GodotImportSettings] = None,
    godot_res_path: Optional[str] = None,
) -> Path:
    """Write a .import file next to the image.

    Returns:
        Path to the created .import file.
    """
    p = Path(image_path)
    import_path = p.with_suffix(p.suffix + ".import")
    content = generate_import_file(p, settings, godot_res_path)
    import_path.write_text(content, encoding="utf-8")
    return import_path


def _generate_uid(resource_path: str) -> str:
    """Generate a deterministic UID-like string from a resource path.

    Uses a hash to create a short alphanumeric identifier.
    """
    h = hashlib.md5(resource_path.encode()).hexdigest()[:12]
    return h


# ===================================================================
# SpriteFrames resource generation
# ===================================================================

def generate_sprite_frames_tres(
    animations: Sequence[SpriteFramesDef],
    output_name: str = "sprite_frames",
) -> str:
    """Generate a Godot SpriteFrames .tres resource file content.

    This creates an animated sprite resource that can be loaded by
    AnimatedSprite2D nodes in Godot 4.x.

    Args:
        animations: List of animation definitions, each referencing a
                    sprite sheet texture.
        output_name: Name for the resource.

    Returns:
        String content of the .tres file.
    """
    lines: list[str] = []

    # Header
    lines.append('[gd_resource type="SpriteFrames" load_steps={} format=3]'.format(
        1 + len(animations)  # resource + textures
    ))
    lines.append("")

    # External texture resources
    for i, anim in enumerate(animations, 1):
        lines.append(
            f'[ext_resource type="Texture2D" '
            f'path="{anim.texture_path}" id="{i}"]'
        )
    lines.append("")

    # SpriteFrames resource
    lines.append("[resource]")

    # Build animations array
    for i, anim in enumerate(animations):
        anim_prefix = f"animations/{i}"
        lines.append(f'{anim_prefix}/name = "{anim.name}"')
        lines.append(f'{anim_prefix}/speed = {anim.fps}')
        lines.append(f'{anim_prefix}/loop = {str(anim.loop).lower()}')

        # Build frame list
        # For atlas-based sprites, we define AtlasTexture sub-resources
        frame_lines: list[str] = []
        for frame_idx in range(anim.frame_count):
            col = frame_idx % anim.columns
            row = frame_idx // anim.columns
            x = col * anim.frame_width
            y = row * anim.frame_height

            frame_lines.append(
                f'{anim_prefix}/frames/{frame_idx}/texture = ExtResource("{i + 1}")'
            )
            frame_lines.append(
                f'{anim_prefix}/frames/{frame_idx}/duration = 1.0'
            )
            # For region-based frames, use atlas
            frame_lines.append(
                f'{anim_prefix}/frames/{frame_idx}/atlas_coords = Vector2({x}, {y})'
            )
            frame_lines.append(
                f'{anim_prefix}/frames/{frame_idx}/region = Rect2({x}, {y}, '
                f'{anim.frame_width}, {anim.frame_height})'
            )

        lines.extend(frame_lines)
        lines.append("")

    return "\n".join(lines) + "\n"


def write_sprite_frames_tres(
    animations: Sequence[SpriteFramesDef],
    output_path: Union[str, Path],
) -> Path:
    """Write a SpriteFrames .tres resource file.

    Returns:
        Path to the created .tres file.
    """
    p = Path(output_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    content = generate_sprite_frames_tres(animations, p.stem)
    p.write_text(content, encoding="utf-8")
    return p


def generate_simple_sprite_frames(
    texture_path: str,
    frame_width: int,
    frame_height: int,
    animations: dict[str, tuple[int, int]],
    fps: float = 10.0,
    columns: int = 0,
) -> str:
    """Generate SpriteFrames resource with named animations from a single sheet.

    Args:
        texture_path: Godot resource path to the sprite sheet.
        frame_width: Width of each frame.
        frame_height: Height of each frame.
        animations: Dict of {name: (start_frame, end_frame)} inclusive ranges.
        fps: Animation speed.
        columns: Columns in the sprite sheet (0 = auto from image width).

    Returns:
        .tres file content string.
    """
    defs: list[SpriteFramesDef] = []
    for name, (start, end) in animations.items():
        count = end - start + 1
        defs.append(SpriteFramesDef(
            name=name,
            texture_path=texture_path,
            frame_width=frame_width,
            frame_height=frame_height,
            frame_count=count,
            columns=columns if columns > 0 else count,
            fps=fps,
            loop=name in ("idle", "walk", "run"),  # Auto-detect looping
        ))
    return generate_sprite_frames_tres(defs)


# ===================================================================
# Import presets
# ===================================================================

@dataclass
class ImportPreset:
    """A reusable import preset configuration."""
    name: str
    description: str
    settings: GodotImportSettings
    file_patterns: list[str] = field(default_factory=lambda: ["*.png"])


# Built-in presets
PRESET_PIXEL_ART = ImportPreset(
    name="pixel_art",
    description="Standard pixel art settings (nearest filter, lossless, no mipmaps)",
    settings=GodotImportSettings(),
    file_patterns=["*.png"],
)

PRESET_PIXEL_ART_TILESET = ImportPreset(
    name="pixel_art_tileset",
    description="Tileset-specific settings (nearest filter, lossless)",
    settings=GodotImportSettings(
        fix_alpha_border=False,  # Tilesets don't need alpha border fix
    ),
    file_patterns=["*tileset*.png", "*tiles*.png"],
)

PRESET_UI = ImportPreset(
    name="pixel_art_ui",
    description="UI element settings (nearest filter, lossless)",
    settings=GodotImportSettings(
        fix_alpha_border=True,
        premult_alpha=True,  # Better for UI alpha blending
    ),
    file_patterns=["*ui*.png", "*button*.png", "*panel*.png"],
)

BUILTIN_PRESETS: dict[str, ImportPreset] = {
    "pixel_art": PRESET_PIXEL_ART,
    "tileset": PRESET_PIXEL_ART_TILESET,
    "ui": PRESET_UI,
}


def save_import_preset(preset: ImportPreset, path: Union[str, Path]) -> Path:
    """Save an import preset as a JSON file."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "name": preset.name,
        "description": preset.description,
        "file_patterns": preset.file_patterns,
        "settings": {
            "filter_mode": preset.settings.filter_mode,
            "compress_mode": preset.settings.compress_mode,
            "mipmaps": preset.settings.mipmaps,
            "fix_alpha_border": preset.settings.fix_alpha_border,
            "premult_alpha": preset.settings.premult_alpha,
            "detect_3d": preset.settings.detect_3d,
        },
    }
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return p


def load_import_preset(path: Union[str, Path]) -> ImportPreset:
    """Load an import preset from a JSON file."""
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8"))
    settings = GodotImportSettings(**data.get("settings", {}))
    return ImportPreset(
        name=data.get("name", p.stem),
        description=data.get("description", ""),
        settings=settings,
        file_patterns=data.get("file_patterns", ["*.png"]),
    )


# ===================================================================
# Batch import
# ===================================================================

def batch_import(
    directory: Union[str, Path],
    settings: Optional[GodotImportSettings] = None,
    pattern: str = "*.png",
    godot_base_path: str = "res://",
    recursive: bool = True,
) -> list[Path]:
    """Generate .import files for all matching images in a directory.

    Args:
        directory: Directory to scan for images.
        settings: Import settings to apply.
        pattern: Glob pattern for matching files.
        godot_base_path: Base Godot resource path (e.g., "res://assets/sprites/").
        recursive: If True, scan subdirectories.

    Returns:
        List of created .import file paths.
    """
    s = settings or GodotImportSettings()
    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise FileNotFoundError(f"Directory not found: {dir_path}")

    glob_method = dir_path.rglob if recursive else dir_path.glob
    files = sorted(glob_method(pattern))

    created: list[Path] = []
    for f in files:
        # Skip files that aren't actual images
        if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp", ".svg"):
            continue

        # Calculate relative Godot path
        rel = f.relative_to(dir_path)
        godot_path = godot_base_path.rstrip("/") + "/" + str(rel).replace("\\", "/")

        import_path = write_import_file(f, s, godot_path)
        created.append(import_path)

    return created


def batch_import_with_presets(
    directory: Union[str, Path],
    presets: Optional[Sequence[ImportPreset]] = None,
    godot_base_path: str = "res://",
    recursive: bool = True,
) -> list[Path]:
    """Batch import using pattern-matched presets.

    Each preset defines file patterns; images matching a preset's patterns
    use that preset's settings. Unmatched files use the default pixel_art preset.
    """
    if presets is None:
        presets = list(BUILTIN_PRESETS.values())

    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise FileNotFoundError(f"Directory not found: {dir_path}")

    glob_method = dir_path.rglob if recursive else dir_path.glob
    all_pngs = sorted(glob_method("*.png"))

    created: list[Path] = []
    for f in all_pngs:
        # Find matching preset
        matched_preset = PRESET_PIXEL_ART  # Default
        for preset in presets:
            for pat in preset.file_patterns:
                if f.match(pat):
                    matched_preset = preset
                    break

        rel = f.relative_to(dir_path)
        godot_path = godot_base_path.rstrip("/") + "/" + str(rel).replace("\\", "/")
        import_path = write_import_file(f, matched_preset.settings, godot_path)
        created.append(import_path)

    return created


# ===================================================================
# Godot project helper: project.godot import defaults
# ===================================================================

def generate_import_defaults_snippet() -> str:
    """Generate the import defaults section for a Godot project.godot file.

    This sets project-wide defaults so that all new textures import
    with pixel-art-friendly settings.

    Returns:
        String to add to project.godot.
    """
    return """
[importer_defaults]

texture={
"compress/mode": 0,
"detect_3d/compress_to": 0,
"mipmaps/generate": false,
"process/fix_alpha_border": true,
"process/premult_alpha": false
}

[rendering]

textures/canvas_textures/default_texture_filter=0
textures/canvas_textures/default_texture_repeat=0
"""


# ===================================================================
# Demo
# ===================================================================

if __name__ == "__main__":
    print("asset_importer.py - Godot Import Helper")
    print("=" * 50)

    out_dir = Path(__file__).parent / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Generate a sample .import file
    sample_import = generate_import_file(
        "player_walk.png",
        godot_res_path="res://assets/sprites/player_walk.png",
    )
    import_path = out_dir / "player_walk.png.import"
    import_path.write_text(sample_import, encoding="utf-8")
    print(f"  Sample .import file: {import_path}")

    # Generate SpriteFrames resource
    animations = [
        SpriteFramesDef(
            name="idle",
            texture_path="res://assets/sprites/player_idle.png",
            frame_width=16, frame_height=16,
            frame_count=4, columns=4,
            fps=8.0, loop=True,
        ),
        SpriteFramesDef(
            name="walk",
            texture_path="res://assets/sprites/player_walk.png",
            frame_width=16, frame_height=16,
            frame_count=6, columns=6,
            fps=10.0, loop=True,
        ),
        SpriteFramesDef(
            name="attack",
            texture_path="res://assets/sprites/player_attack.png",
            frame_width=24, frame_height=24,
            frame_count=5, columns=5,
            fps=12.0, loop=False,
        ),
    ]
    tres_path = write_sprite_frames_tres(animations, out_dir / "player.tres")
    print(f"  SpriteFrames resource: {tres_path}")

    # Simple sprite frames from a single sheet
    simple_tres = generate_simple_sprite_frames(
        "res://assets/sprites/player_sheet.png",
        frame_width=16, frame_height=16,
        animations={
            "idle": (0, 3),
            "walk": (4, 9),
            "attack": (10, 14),
            "death": (15, 22),
        },
        fps=10.0,
        columns=8,
    )
    simple_path = out_dir / "player_simple.tres"
    simple_path.write_text(simple_tres, encoding="utf-8")
    print(f"  Simple SpriteFrames: {simple_path}")

    # Save import presets
    for name, preset in BUILTIN_PRESETS.items():
        preset_path = save_import_preset(preset, out_dir / f"preset_{name}.json")
        print(f"  Preset '{name}': {preset_path}")

    # Project defaults snippet
    defaults = generate_import_defaults_snippet()
    defaults_path = out_dir / "godot_import_defaults.txt"
    defaults_path.write_text(defaults, encoding="utf-8")
    print(f"  Project defaults snippet: {defaults_path}")

    # Batch import demo (on the output directory itself)
    print(f"\n  Batch importing PNGs from {out_dir}...")
    created = batch_import(
        out_dir,
        pattern="*.png",
        godot_base_path="res://assets/art/",
        recursive=False,
    )
    print(f"  Created {len(created)} .import files")
    for ip in created[:5]:
        print(f"    - {ip.name}")
    if len(created) > 5:
        print(f"    ... and {len(created) - 5} more")

    print(f"\nAll import files saved to {out_dir}")
