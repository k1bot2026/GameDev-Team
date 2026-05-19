"""
preview_gen.py - Preview Generator for Review

Generate comprehensive review preview images containing:
- Original size (1:1)
- Enlarged versions (4x and 8x, nearest-neighbor)
- Pixel grid overlay on enlarged version
- Palette strip showing used colors
- Animation strip (all frames side by side)
- Comparison mode (old vs new side by side)
- Labels and metadata text

Requirements: Pillow, pixel_artist.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence, Union

from PIL import Image, ImageDraw, ImageFont

from pixel_artist import (
    Color,
    Palette,
    TRANSPARENT,
    BLACK,
    WHITE,
    composite,
    create_image,
    darken,
    draw_filled_rect,
    draw_line,
    draw_rect,
    draw_text,
    extract_palette,
    lighten,
    put_pixel,
    rgb,
    rgba,
    rgba_to_hex,
    save_png,
    scale_nearest,
    stamp,
)


# ===================================================================
# Configuration
# ===================================================================

@dataclass
class PreviewConfig:
    """Configuration for preview generation."""
    bg_color: Color = rgb(40, 40, 50)
    label_color: Color = rgb(200, 200, 210)
    grid_color: Color = rgba(255, 255, 255, 40)
    border_color: Color = rgb(80, 80, 100)
    section_padding: int = 16
    label_height: int = 14
    show_1x: bool = True
    show_4x: bool = True
    show_8x: bool = True
    show_grid: bool = True
    show_palette: bool = True
    show_metadata: bool = True
    scale_factors: list[int] | None = None  # Override default scales


# ===================================================================
# Grid overlay
# ===================================================================

def add_grid_overlay(
    img: Image.Image,
    cell_size: int,
    grid_color: Color = rgba(255, 255, 255, 40),
) -> Image.Image:
    """Add a pixel grid overlay to an enlarged sprite image.

    Draws lines every *cell_size* pixels to show the original pixel boundaries.
    """
    result = img.copy().convert("RGBA")
    overlay = create_image(result.width, result.height)

    # Vertical lines
    for x in range(0, result.width, cell_size):
        draw_line(overlay, x, 0, x, result.height - 1, grid_color)

    # Horizontal lines
    for y in range(0, result.height, cell_size):
        draw_line(overlay, 0, y, result.width - 1, y, grid_color)

    result = composite(result, overlay)
    return result


# ===================================================================
# Palette strip
# ===================================================================

def create_palette_strip(
    palette: Palette,
    swatch_size: int = 10,
    max_width: int = 400,
    show_count: bool = True,
) -> Image.Image:
    """Create a horizontal color strip showing palette colors.

    Returns:
        RGBA Image of the palette strip.
    """
    n = len(palette)
    if n == 0:
        return create_image(1, 1)

    # Calculate layout
    swatches_per_row = min(n, max_width // (swatch_size + 1))
    rows = math.ceil(n / swatches_per_row)

    strip_w = swatches_per_row * (swatch_size + 1) + 1
    label_h = 14 if show_count else 0
    strip_h = rows * (swatch_size + 1) + 1 + label_h

    img = create_image(strip_w, strip_h)

    # Draw swatches
    for i, color in enumerate(palette):
        col = i % swatches_per_row
        row = i // swatches_per_row
        x = col * (swatch_size + 1) + 1
        y = row * (swatch_size + 1) + 1
        draw_filled_rect(img, x, y, swatch_size, swatch_size, color)

    # Count label
    if show_count:
        draw_text(img, 1, rows * (swatch_size + 1) + 2,
                  f"{n} colors", rgb(180, 180, 190))

    return img


# ===================================================================
# Animation strip
# ===================================================================

def create_animation_strip(
    frames: Sequence[Image.Image],
    scale: int = 4,
    padding: int = 2,
    show_indices: bool = True,
    max_width: int = 800,
) -> Image.Image:
    """Create a horizontal strip of animation frames for review.

    Args:
        frames: List of animation frames.
        scale: Scale factor for each frame.
        padding: Padding between frames.
        show_indices: Show frame index numbers below each frame.
        max_width: Maximum width before wrapping to a new row.

    Returns:
        RGBA Image of the animation strip.
    """
    if not frames:
        return create_image(1, 1)

    fw = frames[0].width * scale
    fh = frames[0].height * scale
    n = len(frames)

    frames_per_row = min(n, max(1, max_width // (fw + padding)))
    rows = math.ceil(n / frames_per_row)

    label_h = 12 if show_indices else 0
    strip_w = frames_per_row * (fw + padding) - padding
    strip_h = rows * (fh + padding + label_h) - padding

    img = create_image(strip_w, strip_h)

    for i, frame in enumerate(frames):
        col = i % frames_per_row
        row = i // frames_per_row
        x = col * (fw + padding)
        y = row * (fh + padding + label_h)

        scaled = scale_nearest(frame, scale)
        stamp(img, scaled, x, y)

        # Frame border
        draw_rect(img, x, y, fw, fh, rgba(100, 100, 120, 128))

        if show_indices:
            draw_text(img, x + 2, y + fh + 1, str(i), rgb(160, 160, 180))

    return img


# ===================================================================
# Section rendering helpers
# ===================================================================

def _draw_section_label(
    img: Image.Image, x: int, y: int, text: str, color: Color = rgb(200, 200, 210),
) -> int:
    """Draw a section label and return the y-position after the label."""
    draw_text(img, x, y, text, color)
    return y + 14


def _draw_border(
    img: Image.Image, x: int, y: int, w: int, h: int,
    border_color: Color = rgb(80, 80, 100),
) -> None:
    """Draw a thin border around a region."""
    draw_rect(img, x - 1, y - 1, w + 2, h + 2, border_color)


# ===================================================================
# Main preview generator
# ===================================================================

def generate_preview(
    sprite: Image.Image,
    config: Optional[PreviewConfig] = None,
    name: str = "sprite",
    animation_frames: Optional[Sequence[Image.Image]] = None,
    metadata_lines: Optional[list[str]] = None,
) -> Image.Image:
    """Generate a comprehensive review preview image.

    Includes original size, scaled versions with grid, palette strip,
    animation strip, and metadata.

    Args:
        sprite: The sprite image to preview.
        config: Preview configuration.
        name: Display name for the sprite.
        animation_frames: Optional animation frames for strip display.
        metadata_lines: Optional additional metadata text lines.

    Returns:
        RGBA preview Image.
    """
    cfg = config or PreviewConfig()
    pad = cfg.section_padding
    scales = cfg.scale_factors or []
    if not scales:
        scales = []
        if cfg.show_1x:
            scales.append(1)
        if cfg.show_4x:
            scales.append(4)
        if cfg.show_8x:
            scales.append(8)

    # Extract palette
    palette = extract_palette(sprite)

    # --- Pre-render all sections to calculate total size ---

    sections: list[tuple[str, Image.Image]] = []

    # Scaled versions
    for factor in scales:
        scaled = scale_nearest(sprite, factor)
        if cfg.show_grid and factor >= 4:
            scaled = add_grid_overlay(scaled, factor, cfg.grid_color)
        label = f"{factor}x ({scaled.width}x{scaled.height})"
        sections.append((label, scaled))

    # Palette strip
    if cfg.show_palette and palette:
        palette_strip = create_palette_strip(palette, swatch_size=10, max_width=400)
        sections.append(("Palette", palette_strip))

    # Animation strip
    if animation_frames:
        anim_strip = create_animation_strip(animation_frames, scale=4, padding=2)
        sections.append(("Animation Frames", anim_strip))

    # Calculate layout
    total_w = pad * 2
    max_section_w = 0
    total_h = pad  # Top margin

    # Title
    total_h += 16  # Title line
    total_h += 4   # Spacing after title

    for label, section_img in sections:
        section_w = section_img.width
        section_h = section_img.height
        max_section_w = max(max_section_w, section_w)
        total_h += cfg.label_height + section_h + pad

    # Metadata
    if cfg.show_metadata:
        meta_lines = [
            f"Size: {sprite.width}x{sprite.height}",
            f"Colors: {len(palette)}",
        ]
        if animation_frames:
            meta_lines.append(f"Frames: {len(animation_frames)}")
        if metadata_lines:
            meta_lines.extend(metadata_lines)
        total_h += cfg.label_height + len(meta_lines) * 12 + pad

    total_w = max(total_w + max_section_w, 200)
    total_h = max(total_h, 100)

    # --- Render preview ---
    preview = create_image(total_w, total_h, cfg.bg_color)

    cur_x = pad
    cur_y = pad

    # Title
    draw_text(preview, cur_x, cur_y, f"Preview: {name}", cfg.label_color)
    cur_y += 16
    draw_line(preview, cur_x, cur_y, total_w - pad, cur_y,
              darken(cfg.label_color, 0.5))
    cur_y += 4

    # Sections
    for label, section_img in sections:
        cur_y = _draw_section_label(preview, cur_x, cur_y, label, cfg.label_color)
        _draw_border(preview, cur_x, cur_y, section_img.width, section_img.height,
                     cfg.border_color)
        stamp(preview, section_img, cur_x, cur_y)
        cur_y += section_img.height + pad

    # Metadata
    if cfg.show_metadata:
        cur_y = _draw_section_label(preview, cur_x, cur_y, "Info", cfg.label_color)
        all_meta = [f"Size: {sprite.width}x{sprite.height}",
                    f"Colors: {len(palette)}"]
        if animation_frames:
            all_meta.append(f"Frames: {len(animation_frames)}")
        if metadata_lines:
            all_meta.extend(metadata_lines)
        for line in all_meta:
            draw_text(preview, cur_x + 4, cur_y, line, rgb(160, 160, 175))
            cur_y += 12

    return preview


# ===================================================================
# Comparison preview
# ===================================================================

def generate_comparison(
    old_sprite: Image.Image,
    new_sprite: Image.Image,
    config: Optional[PreviewConfig] = None,
    old_name: str = "Before",
    new_name: str = "After",
    scale: int = 8,
) -> Image.Image:
    """Generate a side-by-side comparison preview.

    Shows old and new sprites at original size and scaled, with palettes.

    Args:
        old_sprite: The original sprite.
        new_sprite: The modified sprite.
        config: Preview configuration.
        old_name: Label for old sprite.
        new_name: Label for new sprite.
        scale: Scale factor for enlarged versions.

    Returns:
        RGBA comparison Image.
    """
    cfg = config or PreviewConfig()
    pad = cfg.section_padding

    old_scaled = scale_nearest(old_sprite, scale)
    new_scaled = scale_nearest(new_sprite, scale)
    if cfg.show_grid:
        old_scaled = add_grid_overlay(old_scaled, scale, cfg.grid_color)
        new_scaled = add_grid_overlay(new_scaled, scale, cfg.grid_color)

    old_palette = extract_palette(old_sprite)
    new_palette = extract_palette(new_sprite)
    old_strip = create_palette_strip(old_palette, 8, max_width=200, show_count=True)
    new_strip = create_palette_strip(new_palette, 8, max_width=200, show_count=True)

    # Layout: side by side columns
    col_w = max(old_scaled.width, new_scaled.width, old_strip.width, new_strip.width)
    separator = 8

    total_w = pad + col_w + separator + col_w + pad
    total_h = pad + 16 + 4  # title + gap

    # 1x row
    row_1x_h = max(old_sprite.height, new_sprite.height) + cfg.label_height + pad
    # Scaled row
    row_scaled_h = max(old_scaled.height, new_scaled.height) + cfg.label_height + pad
    # Palette row
    row_palette_h = max(old_strip.height, new_strip.height) + cfg.label_height + pad

    total_h += row_1x_h + row_scaled_h + row_palette_h + pad

    preview = create_image(total_w, total_h, cfg.bg_color)

    # Title
    cur_y = pad
    draw_text(preview, pad, cur_y, "Comparison", cfg.label_color)
    cur_y += 16
    draw_line(preview, pad, cur_y, total_w - pad, cur_y,
              darken(cfg.label_color, 0.5))
    cur_y += 4

    left_x = pad
    right_x = pad + col_w + separator

    # Column headers
    draw_text(preview, left_x, cur_y, old_name, rgb(200, 100, 100))
    draw_text(preview, right_x, cur_y, new_name, rgb(100, 200, 100))
    cur_y += cfg.label_height

    # Separator line
    sep_x = pad + col_w + separator // 2
    draw_line(preview, sep_x, cur_y, sep_x, total_h - pad,
              darken(cfg.label_color, 0.6))

    # 1x row
    cur_y = _draw_section_label(preview, left_x, cur_y, "1x", cfg.label_color)
    _draw_section_label(preview, right_x, cur_y - cfg.label_height, "1x", cfg.label_color)
    stamp(preview, old_sprite, left_x, cur_y)
    stamp(preview, new_sprite, right_x, cur_y)
    cur_y += max(old_sprite.height, new_sprite.height) + pad

    # Scaled row
    cur_y = _draw_section_label(preview, left_x, cur_y, f"{scale}x", cfg.label_color)
    _draw_section_label(preview, right_x, cur_y - cfg.label_height, f"{scale}x", cfg.label_color)
    _draw_border(preview, left_x, cur_y, old_scaled.width, old_scaled.height, cfg.border_color)
    _draw_border(preview, right_x, cur_y, new_scaled.width, new_scaled.height, cfg.border_color)
    stamp(preview, old_scaled, left_x, cur_y)
    stamp(preview, new_scaled, right_x, cur_y)
    cur_y += max(old_scaled.height, new_scaled.height) + pad

    # Palette row
    cur_y = _draw_section_label(preview, left_x, cur_y, "Palette", cfg.label_color)
    _draw_section_label(preview, right_x, cur_y - cfg.label_height, "Palette", cfg.label_color)
    stamp(preview, old_strip, left_x, cur_y)
    stamp(preview, new_strip, right_x, cur_y)

    return preview


# ===================================================================
# Demo
# ===================================================================

if __name__ == "__main__":
    print("preview_gen.py - Preview Generator")
    print("=" * 50)

    out_dir = Path(__file__).parent / "output"

    # Create a test sprite
    from pixel_artist import draw_circle, draw_filled_rect as dfr

    sprite = create_image(16, 16)
    dfr(sprite, 0, 0, 16, 16, rgb(40, 40, 60))
    draw_circle(sprite, 8, 8, 5, rgb(200, 80, 80), fill_color=rgb(200, 80, 80))
    draw_circle(sprite, 8, 8, 3, rgb(240, 120, 80), fill_color=rgb(240, 120, 80))
    put_pixel(sprite, 8, 8, rgb(255, 220, 100))

    # Generate preview
    preview = generate_preview(
        sprite,
        name="test_fireball",
        metadata_lines=["Type: Projectile", "Animation: 8 frames"],
    )
    save_png(preview, out_dir / "preview_sprite.png")
    print(f"  Preview saved: {out_dir / 'preview_sprite.png'}")

    # Create animation frames for preview
    anim_frames = []
    for i in range(6):
        frame = create_image(16, 16)
        r = 3 + i % 4
        color = rgb(200 + i * 8, 80 + i * 20, 80 - i * 10)
        draw_circle(frame, 8, 8, r, color, fill_color=color)
        anim_frames.append(frame)

    preview_anim = generate_preview(
        sprite,
        name="fireball_animated",
        animation_frames=anim_frames,
        metadata_lines=["Type: Projectile", "FPS: 12"],
    )
    save_png(preview_anim, out_dir / "preview_animated.png")
    print(f"  Animated preview: {out_dir / 'preview_animated.png'}")

    # Comparison preview
    sprite_modified = create_image(16, 16)
    dfr(sprite_modified, 0, 0, 16, 16, rgb(40, 40, 60))
    draw_circle(sprite_modified, 8, 8, 5, rgb(80, 80, 200), fill_color=rgb(80, 80, 200))
    draw_circle(sprite_modified, 8, 8, 3, rgb(80, 120, 240), fill_color=rgb(80, 120, 240))
    put_pixel(sprite_modified, 8, 8, rgb(200, 220, 255))

    comparison = generate_comparison(
        sprite, sprite_modified,
        old_name="Fire", new_name="Ice", scale=8,
    )
    save_png(comparison, out_dir / "preview_comparison.png")
    print(f"  Comparison: {out_dir / 'preview_comparison.png'}")

    # Grid overlay demo
    big = scale_nearest(sprite, 8)
    gridded = add_grid_overlay(big, 8)
    save_png(gridded, out_dir / "preview_grid_overlay.png")
    print(f"  Grid overlay: {out_dir / 'preview_grid_overlay.png'}")

    print(f"\nAll previews saved to {out_dir}")
