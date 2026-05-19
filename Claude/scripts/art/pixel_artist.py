"""
pixel_artist.py - Core Pixel Art Library

Provides foundational utilities for programmatic pixel art creation:
- Color and palette management
- Pixel-level drawing primitives (line, rect, circle, fill)
- Image creation with transparency support
- Color distance calculation and palette snapping
- Nearest-neighbor scaling
- PNG export with correct settings for pixel art

All other scripts in this toolkit import from this module.

Requirements: Pillow (pip install Pillow)
"""

from __future__ import annotations

import colorsys
import json
import math
from pathlib import Path
from typing import Optional, Sequence, Union

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Type aliases
# ---------------------------------------------------------------------------
Color = tuple[int, int, int, int]       # RGBA
ColorRGB = tuple[int, int, int]         # RGB without alpha
Palette = list[Color]
Coord = tuple[int, int]

# ---------------------------------------------------------------------------
# Built-in micro-palettes (full palettes live in palette_manager.py)
# ---------------------------------------------------------------------------
TRANSPARENT: Color = (0, 0, 0, 0)
BLACK: Color = (0, 0, 0, 255)
WHITE: Color = (255, 255, 255, 255)

DEFAULT_OUTLINE_COLOR: Color = (34, 32, 52, 255)


# ===================================================================
# Color helpers
# ===================================================================

def rgba(r: int, g: int, b: int, a: int = 255) -> Color:
    """Create an RGBA color tuple, clamping each channel to 0-255."""
    return (
        max(0, min(255, r)),
        max(0, min(255, g)),
        max(0, min(255, b)),
        max(0, min(255, a)),
    )


def rgb(r: int, g: int, b: int) -> Color:
    """Create a fully opaque RGBA color from RGB values."""
    return rgba(r, g, b, 255)


def hex_to_rgba(hex_str: str) -> Color:
    """Convert a hex color string (#RRGGBB or #RRGGBBAA) to RGBA tuple.

    Accepts formats: '#RRGGBB', 'RRGGBB', '#RRGGBBAA', 'RRGGBBAA',
    '#RGB', 'RGB'.
    """
    h = hex_str.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) == 6:
        h += "ff"
    if len(h) != 8:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return rgba(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16))


def rgba_to_hex(color: Color, include_alpha: bool = False) -> str:
    """Convert an RGBA tuple to a hex string."""
    if include_alpha:
        return "#{:02x}{:02x}{:02x}{:02x}".format(*color)
    return "#{:02x}{:02x}{:02x}".format(*color[:3])


def color_distance(c1: Color, c2: Color) -> float:
    """Compute weighted Euclidean distance between two RGBA colors.

    Uses the redmean approximation for perceptual color distance.
    Alpha difference is also factored in.
    """
    r_mean = (c1[0] + c2[0]) / 2.0
    dr = c1[0] - c2[0]
    dg = c1[1] - c2[1]
    db = c1[2] - c2[2]
    da = c1[3] - c2[3]
    return math.sqrt(
        (2 + r_mean / 256) * dr * dr
        + 4 * dg * dg
        + (2 + (255 - r_mean) / 256) * db * db
        + da * da
    )


def nearest_palette_color(color: Color, palette: Palette) -> Color:
    """Return the palette color closest to *color* by perceptual distance.

    Fully transparent pixels (alpha == 0) are left unchanged.
    """
    if color[3] == 0:
        return TRANSPARENT
    best = palette[0]
    best_dist = color_distance(color, best)
    for pc in palette[1:]:
        d = color_distance(color, pc)
        if d < best_dist:
            best_dist = d
            best = pc
    return best


def snap_image_to_palette(img: Image.Image, palette: Palette) -> Image.Image:
    """Return a copy of *img* with every pixel snapped to the nearest palette color."""
    result = img.copy().convert("RGBA")
    pixels = result.load()
    w, h = result.size
    for y in range(h):
        for x in range(w):
            pixels[x, y] = nearest_palette_color(pixels[x, y], palette)
    return result


def lighten(color: Color, amount: float = 0.2) -> Color:
    """Return a lighter version of *color*. *amount* is 0-1."""
    r, g, b, a = color
    return rgba(
        int(r + (255 - r) * amount),
        int(g + (255 - g) * amount),
        int(b + (255 - b) * amount),
        a,
    )


def darken(color: Color, amount: float = 0.2) -> Color:
    """Return a darker version of *color*. *amount* is 0-1."""
    r, g, b, a = color
    return rgba(
        int(r * (1 - amount)),
        int(g * (1 - amount)),
        int(b * (1 - amount)),
        a,
    )


def lerp_color(c1: Color, c2: Color, t: float) -> Color:
    """Linearly interpolate between two colors. *t* in [0, 1]."""
    t = max(0.0, min(1.0, t))
    return rgba(
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
        int(c1[3] + (c2[3] - c1[3]) * t),
    )


def generate_color_ramp(
    base_color: Color, steps: int = 5, hue_shift: float = 0.02
) -> list[Color]:
    """Generate a color ramp from dark to light with optional hue shift.

    Returns *steps* colors ranging from a dark shadow to a bright highlight,
    centered on *base_color*.
    """
    r, g, b, a = base_color
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    ramp: list[Color] = []
    for i in range(steps):
        t = i / max(steps - 1, 1)
        cur_v = 0.15 + t * 0.80  # value from dark to bright
        cur_s = s * (1.0 - t * 0.25)  # desaturate slightly toward highlight
        cur_h = (h + hue_shift * (t - 0.5)) % 1.0
        cr, cg, cb = colorsys.hsv_to_rgb(cur_h, cur_s, cur_v)
        ramp.append(rgba(int(cr * 255), int(cg * 255), int(cb * 255), a))
    return ramp


# ===================================================================
# Image creation
# ===================================================================

def create_image(width: int, height: int, bg_color: Color = TRANSPARENT) -> Image.Image:
    """Create a new RGBA image filled with *bg_color*."""
    img = Image.new("RGBA", (width, height), bg_color)
    return img


# ===================================================================
# Pixel-level drawing primitives
# ===================================================================

def put_pixel(img: Image.Image, x: int, y: int, color: Color) -> None:
    """Set a single pixel, respecting image bounds."""
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def get_pixel(img: Image.Image, x: int, y: int) -> Color:
    """Get a single pixel color, returning TRANSPARENT if out of bounds."""
    if 0 <= x < img.width and 0 <= y < img.height:
        px = img.getpixel((x, y))
        if len(px) == 3:
            return (*px, 255)
        return px
    return TRANSPARENT


def draw_line(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: Color
) -> None:
    """Draw a 1-pixel line using Bresenham's algorithm."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_pixel(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_rect(
    img: Image.Image, x: int, y: int, w: int, h: int, color: Color,
    fill_color: Optional[Color] = None,
) -> None:
    """Draw an axis-aligned rectangle outline. Optionally fill."""
    if fill_color is not None:
        for fy in range(y, y + h):
            for fx in range(x, x + w):
                put_pixel(img, fx, fy, fill_color)
    # Top and bottom edges
    for fx in range(x, x + w):
        put_pixel(img, fx, y, color)
        put_pixel(img, fx, y + h - 1, color)
    # Left and right edges
    for fy in range(y, y + h):
        put_pixel(img, x, fy, color)
        put_pixel(img, x + w - 1, fy, color)


def draw_filled_rect(
    img: Image.Image, x: int, y: int, w: int, h: int, color: Color
) -> None:
    """Draw a filled rectangle with no separate outline."""
    for fy in range(y, y + h):
        for fx in range(x, x + w):
            put_pixel(img, fx, fy, color)


def draw_circle(
    img: Image.Image, cx: int, cy: int, radius: int, color: Color,
    fill_color: Optional[Color] = None,
) -> None:
    """Draw a circle using the midpoint algorithm. Optionally fill."""
    if fill_color is not None:
        for fy in range(cy - radius, cy + radius + 1):
            for fx in range(cx - radius, cx + radius + 1):
                if (fx - cx) ** 2 + (fy - cy) ** 2 <= radius * radius:
                    put_pixel(img, fx, fy, fill_color)
    # Outline via midpoint circle
    x = radius
    y_pos = 0
    err = 1 - radius
    while x >= y_pos:
        for dx, dy in [
            (x, y_pos), (-x, y_pos), (x, -y_pos), (-x, -y_pos),
            (y_pos, x), (-y_pos, x), (y_pos, -x), (-y_pos, -x),
        ]:
            put_pixel(img, cx + dx, cy + dy, color)
        y_pos += 1
        if err < 0:
            err += 2 * y_pos + 1
        else:
            x -= 1
            err += 2 * (y_pos - x) + 1


def draw_ellipse(
    img: Image.Image, cx: int, cy: int, rx: int, ry: int, color: Color,
    fill_color: Optional[Color] = None,
) -> None:
    """Draw an axis-aligned ellipse. Optionally fill."""
    if fill_color is not None:
        for fy in range(cy - ry, cy + ry + 1):
            for fx in range(cx - rx, cx + rx + 1):
                if rx > 0 and ry > 0:
                    if ((fx - cx) / rx) ** 2 + ((fy - cy) / ry) ** 2 <= 1.0:
                        put_pixel(img, fx, fy, fill_color)
    # Outline approximation
    points: set[tuple[int, int]] = set()
    num_steps = max(rx, ry) * 8
    for i in range(num_steps):
        angle = 2 * math.pi * i / num_steps
        px = round(cx + rx * math.cos(angle))
        py = round(cy + ry * math.sin(angle))
        points.add((px, py))
    for px, py in points:
        put_pixel(img, px, py, color)


def flood_fill(
    img: Image.Image, x: int, y: int, color: Color, tolerance: float = 0.0
) -> None:
    """Flood-fill starting at (x, y), replacing the target color region."""
    if x < 0 or x >= img.width or y < 0 or y >= img.height:
        return
    target = get_pixel(img, x, y)
    if target == color:
        return
    stack: list[tuple[int, int]] = [(x, y)]
    visited: set[tuple[int, int]] = set()
    while stack:
        cx, cy = stack.pop()
        if (cx, cy) in visited:
            continue
        if cx < 0 or cx >= img.width or cy < 0 or cy >= img.height:
            continue
        current = get_pixel(img, cx, cy)
        if color_distance(current, target) > tolerance:
            continue
        visited.add((cx, cy))
        put_pixel(img, cx, cy, color)
        stack.extend([(cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)])


# ===================================================================
# Transformations
# ===================================================================

def flip_horizontal(img: Image.Image) -> Image.Image:
    """Return a horizontally flipped copy of *img*."""
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def flip_vertical(img: Image.Image) -> Image.Image:
    """Return a vertically flipped copy of *img*."""
    return img.transpose(Image.FLIP_TOP_BOTTOM)


def rotate_90(img: Image.Image, times: int = 1) -> Image.Image:
    """Rotate image 90 degrees clockwise *times* times."""
    result = img.copy()
    for _ in range(times % 4):
        result = result.transpose(Image.ROTATE_270)
    return result


# ===================================================================
# Scaling
# ===================================================================

def scale_nearest(img: Image.Image, factor: int) -> Image.Image:
    """Scale image using nearest-neighbor interpolation.

    *factor* must be a positive integer.
    """
    if factor < 1:
        raise ValueError("Scale factor must be >= 1")
    new_w = img.width * factor
    new_h = img.height * factor
    return img.resize((new_w, new_h), Image.NEAREST)


# ===================================================================
# Outline generation
# ===================================================================

def generate_outline(
    img: Image.Image, outline_color: Color = DEFAULT_OUTLINE_COLOR,
    outer_only: bool = True,
) -> Image.Image:
    """Generate a pixel-perfect outline around non-transparent pixels.

    If *outer_only* is True, the outline is placed only on transparent pixels
    adjacent to opaque ones (the sprite itself is unchanged). Otherwise,
    opaque edge pixels are recolored.
    """
    result = img.copy().convert("RGBA")
    pixels_src = img.load()
    pixels_dst = result.load()
    w, h = img.size

    def is_opaque(px: int, py: int) -> bool:
        if 0 <= px < w and 0 <= py < h:
            return pixels_src[px, py][3] > 0
        return False

    for y in range(h):
        for x in range(w):
            alpha = pixels_src[x, y][3]
            if outer_only:
                # Place outline on transparent pixels next to opaque ones
                if alpha == 0:
                    if any(is_opaque(x + dx, y + dy) for dx, dy in
                           [(-1, 0), (1, 0), (0, -1), (0, 1)]):
                        pixels_dst[x, y] = outline_color
            else:
                # Recolor opaque edge pixels
                if alpha > 0:
                    if any(not is_opaque(x + dx, y + dy) for dx, dy in
                           [(-1, 0), (1, 0), (0, -1), (0, 1)]):
                        pixels_dst[x, y] = outline_color
    return result


# ===================================================================
# Shadow / highlight layers
# ===================================================================

def apply_shadow(
    img: Image.Image, direction: str = "bottom",
    shadow_color: Optional[Color] = None, amount: float = 0.3,
) -> Image.Image:
    """Apply a directional shadow to opaque pixels.

    *direction* can be 'bottom', 'top', 'left', or 'right'.
    Pixels on that edge of the sprite get darkened by *amount*.
    """
    result = img.copy().convert("RGBA")
    pixels = result.load()
    src_pixels = img.load()
    w, h = img.size

    # Determine neighbor offset based on direction (where light comes FROM)
    offsets = {
        "bottom": (0, 1),
        "top": (0, -1),
        "left": (-1, 0),
        "right": (1, 0),
    }
    dx, dy = offsets.get(direction, (0, 1))

    for y in range(h):
        for x in range(w):
            r, g, b, a = src_pixels[x, y]
            if a == 0:
                continue
            nx, ny = x + dx, y + dy
            # If the neighbor in the shadow direction is transparent or OOB
            neighbor_opaque = (
                0 <= nx < w and 0 <= ny < h and src_pixels[nx, ny][3] > 0
            )
            if not neighbor_opaque:
                if shadow_color:
                    pixels[x, y] = shadow_color
                else:
                    pixels[x, y] = darken((r, g, b, a), amount)
    return result


def apply_highlight(
    img: Image.Image, direction: str = "top",
    highlight_color: Optional[Color] = None, amount: float = 0.25,
) -> Image.Image:
    """Apply a directional highlight to opaque edge pixels.

    Works the same as shadow but lightens instead.
    """
    result = img.copy().convert("RGBA")
    pixels = result.load()
    src_pixels = img.load()
    w, h = img.size

    offsets = {
        "top": (0, -1),
        "bottom": (0, 1),
        "left": (-1, 0),
        "right": (1, 0),
    }
    dx, dy = offsets.get(direction, (0, -1))

    for y in range(h):
        for x in range(w):
            r, g, b, a = src_pixels[x, y]
            if a == 0:
                continue
            nx, ny = x + dx, y + dy
            neighbor_opaque = (
                0 <= nx < w and 0 <= ny < h and src_pixels[nx, ny][3] > 0
            )
            if not neighbor_opaque:
                if highlight_color:
                    pixels[x, y] = highlight_color
                else:
                    pixels[x, y] = lighten((r, g, b, a), amount)
    return result


# ===================================================================
# Compositing
# ===================================================================

def composite(
    base: Image.Image, overlay: Image.Image, x: int = 0, y: int = 0
) -> Image.Image:
    """Paste *overlay* onto *base* at position (x, y) with alpha compositing."""
    result = base.copy().convert("RGBA")
    overlay_rgba = overlay.convert("RGBA")
    result.alpha_composite(overlay_rgba, (x, y))
    return result


def stamp(
    img: Image.Image, stamp_img: Image.Image, x: int, y: int
) -> None:
    """Alpha-composite *stamp_img* onto *img* in-place at (x, y)."""
    img.alpha_composite(stamp_img.convert("RGBA"), (x, y))


# ===================================================================
# Save / export
# ===================================================================

def save_png(
    img: Image.Image, path: Union[str, Path], optimize: bool = False
) -> Path:
    """Save image as PNG with settings appropriate for pixel art.

    - No filtering (PNG filter=0 keeps pixels crisp)
    - Lossless compression
    """
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out), format="PNG", optimize=optimize)
    return out


def save_sprite_sheet(
    frames: Sequence[Image.Image], path: Union[str, Path],
    columns: int = 0, padding: int = 0,
) -> tuple[Path, dict]:
    """Combine *frames* into a sprite sheet and save as PNG.

    Args:
        frames: Sequence of identically-sized RGBA images.
        path: Output file path.
        columns: Number of columns (0 = all frames in one row).
        padding: Pixels of transparent padding between frames.

    Returns:
        Tuple of (saved path, metadata dict).
    """
    if not frames:
        raise ValueError("No frames provided")
    fw, fh = frames[0].size
    n = len(frames)
    cols = columns if columns > 0 else n
    rows = math.ceil(n / cols)

    sheet_w = cols * fw + (cols - 1) * padding
    sheet_h = rows * fh + (rows - 1) * padding
    sheet = create_image(sheet_w, sheet_h)

    for i, frame in enumerate(frames):
        col = i % cols
        row = i // cols
        x = col * (fw + padding)
        y = row * (fh + padding)
        stamp(sheet, frame, x, y)

    out = save_png(sheet, path)
    metadata = {
        "frame_width": fw,
        "frame_height": fh,
        "frame_count": n,
        "columns": cols,
        "rows": rows,
        "padding": padding,
        "sheet_width": sheet_w,
        "sheet_height": sheet_h,
    }
    return out, metadata


# ===================================================================
# Utility: extract unique colors
# ===================================================================

def extract_palette(img: Image.Image) -> Palette:
    """Return a list of unique RGBA colors used in *img*, excluding fully
    transparent pixels.
    """
    img_rgba = img.convert("RGBA")
    pixels = img_rgba.load()
    colors: set[Color] = set()
    for y in range(img_rgba.height):
        for x in range(img_rgba.width):
            c = pixels[x, y]
            if c[3] > 0:
                colors.add(c)
    return sorted(colors, key=lambda c: (c[0], c[1], c[2], c[3]))


# ===================================================================
# Utility: add text label (for previews)
# ===================================================================

def draw_text(
    img: Image.Image, x: int, y: int, text: str, color: Color = WHITE,
) -> None:
    """Draw simple text onto an image using Pillow's default bitmap font."""
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None
    draw.text((x, y), text, fill=color, font=font)


# ===================================================================
# Demo / example usage
# ===================================================================

if __name__ == "__main__":
    print("pixel_artist.py - Core Pixel Art Library")
    print("=" * 50)

    # Create a small demo image
    demo = create_image(32, 32)

    # Draw a filled background rectangle
    draw_filled_rect(demo, 0, 0, 32, 32, rgba(40, 40, 60, 255))

    # Draw a circle
    skin = rgb(255, 200, 150)
    draw_circle(demo, 16, 12, 6, skin, fill_color=skin)

    # Draw eyes
    put_pixel(demo, 14, 11, BLACK)
    put_pixel(demo, 18, 11, BLACK)

    # Draw a body rectangle
    body_color = rgb(80, 120, 200)
    draw_filled_rect(demo, 12, 18, 9, 8, body_color)

    # Draw legs
    leg_color = rgb(60, 80, 140)
    draw_filled_rect(demo, 13, 26, 3, 4, leg_color)
    draw_filled_rect(demo, 18, 26, 3, 4, leg_color)

    # Generate outline
    outlined = generate_outline(demo, DEFAULT_OUTLINE_COLOR)

    # Scale up
    big = scale_nearest(outlined, 8)

    # Save
    out_dir = Path(__file__).parent / "output"
    save_png(demo, out_dir / "demo_character_raw.png")
    save_png(outlined, out_dir / "demo_character_outlined.png")
    save_png(big, out_dir / "demo_character_8x.png")

    # Color ramp demo
    ramp = generate_color_ramp(rgb(100, 150, 200), steps=7)
    ramp_img = create_image(7 * 8, 8)
    for i, c in enumerate(ramp):
        draw_filled_rect(ramp_img, i * 8, 0, 8, 8, c)
    save_png(scale_nearest(ramp_img, 4), out_dir / "demo_color_ramp.png")

    print(f"Demo images saved to {out_dir}")
    print(f"  - demo_character_raw.png (32x32)")
    print(f"  - demo_character_outlined.png (32x32)")
    print(f"  - demo_character_8x.png (256x256)")
    print(f"  - demo_color_ramp.png (color ramp)")
