"""
palette_manager.py - Palette Tools

Comprehensive palette management for pixel art:
- Load palettes from .json, .png, .gpl (GIMP), .hex files
- Save palettes in multiple formats
- Visualize palette as color swatch image
- Apply palette to existing images (snap colors)
- Generate color ramps (light-to-dark with hue shift)
- Sort palettes by hue / saturation / luminance
- Check palette compliance of images
- Built-in popular palettes: PICO-8, Endesga 32, Endesga 64, DawnBringer 32

Requirements: Pillow, pixel_artist.py
"""

from __future__ import annotations

import colorsys
import json
import math
from pathlib import Path
from typing import Optional, Sequence, Union

from PIL import Image

from pixel_artist import (
    Color,
    Palette,
    TRANSPARENT,
    BLACK,
    WHITE,
    color_distance,
    create_image,
    draw_filled_rect,
    draw_text,
    extract_palette,
    hex_to_rgba,
    nearest_palette_color,
    put_pixel,
    rgba,
    rgba_to_hex,
    rgb,
    save_png,
    scale_nearest,
    snap_image_to_palette,
    generate_color_ramp,
)


# ===================================================================
# Built-in palettes
# ===================================================================

# PICO-8 (16 colors)
PICO8: Palette = [
    rgb(0, 0, 0),
    rgb(29, 43, 83),
    rgb(126, 37, 83),
    rgb(0, 135, 81),
    rgb(171, 82, 54),
    rgb(95, 87, 79),
    rgb(194, 195, 199),
    rgb(255, 241, 232),
    rgb(255, 0, 77),
    rgb(255, 163, 0),
    rgb(255, 236, 39),
    rgb(0, 228, 54),
    rgb(41, 173, 255),
    rgb(131, 118, 156),
    rgb(255, 119, 168),
    rgb(255, 204, 170),
]

# DawnBringer 32
DAWNBRINGER_32: Palette = [
    rgb(0, 0, 0),
    rgb(34, 32, 52),
    rgb(69, 40, 60),
    rgb(102, 57, 49),
    rgb(143, 86, 59),
    rgb(223, 113, 38),
    rgb(217, 160, 102),
    rgb(238, 195, 154),
    rgb(251, 242, 54),
    rgb(153, 229, 80),
    rgb(106, 190, 48),
    rgb(55, 148, 110),
    rgb(75, 105, 47),
    rgb(82, 75, 36),
    rgb(50, 60, 57),
    rgb(63, 63, 116),
    rgb(48, 96, 130),
    rgb(91, 110, 225),
    rgb(99, 155, 255),
    rgb(95, 205, 228),
    rgb(203, 219, 252),
    rgb(255, 255, 255),
    rgb(155, 173, 183),
    rgb(132, 126, 135),
    rgb(105, 106, 106),
    rgb(89, 86, 82),
    rgb(118, 66, 138),
    rgb(172, 50, 50),
    rgb(217, 87, 99),
    rgb(215, 123, 186),
    rgb(143, 151, 74),
    rgb(138, 111, 48),
]

# Endesga 32
ENDESGA_32: Palette = [
    rgb(190, 74, 47),
    rgb(215, 118, 67),
    rgb(234, 212, 170),
    rgb(228, 166, 114),
    rgb(184, 111, 80),
    rgb(115, 62, 57),
    rgb(62, 39, 49),
    rgb(162, 38, 51),
    rgb(228, 59, 68),
    rgb(247, 118, 34),
    rgb(254, 174, 52),
    rgb(254, 231, 97),
    rgb(99, 199, 77),
    rgb(62, 137, 72),
    rgb(38, 92, 66),
    rgb(25, 60, 62),
    rgb(18, 78, 137),
    rgb(0, 153, 219),
    rgb(44, 232, 245),
    rgb(192, 203, 220),
    rgb(139, 155, 180),
    rgb(90, 105, 136),
    rgb(58, 68, 102),
    rgb(38, 43, 68),
    rgb(24, 20, 37),
    rgb(255, 0, 68),
    rgb(104, 56, 108),
    rgb(181, 80, 136),
    rgb(246, 117, 122),
    rgb(232, 183, 150),
    rgb(194, 133, 105),
    rgb(255, 255, 255),
]

# Endesga 64
ENDESGA_64: Palette = [
    rgb(255, 0, 64),   rgb(195, 36, 84),   rgb(142, 29, 75),   rgb(93, 24, 63),
    rgb(255, 82, 40),   rgb(225, 57, 28),   rgb(168, 38, 28),   rgb(109, 30, 28),
    rgb(255, 162, 32),  rgb(237, 120, 13),  rgb(192, 84, 13),   rgb(134, 58, 13),
    rgb(255, 227, 71),  rgb(255, 200, 37),  rgb(228, 166, 14),  rgb(187, 130, 14),
    rgb(155, 222, 48),  rgb(109, 190, 22),  rgb(68, 148, 22),   rgb(38, 106, 22),
    rgb(36, 201, 120),  rgb(18, 158, 98),   rgb(14, 118, 80),   rgb(14, 80, 60),
    rgb(0, 204, 255),   rgb(0, 158, 214),   rgb(0, 114, 178),   rgb(0, 76, 135),
    rgb(65, 110, 255),  rgb(42, 75, 215),   rgb(28, 51, 176),   rgb(14, 34, 130),
    rgb(143, 86, 255),  rgb(107, 56, 215),  rgb(76, 36, 178),   rgb(48, 24, 130),
    rgb(215, 60, 220),  rgb(170, 35, 185),  rgb(128, 22, 145),  rgb(86, 14, 105),
    rgb(255, 210, 178), rgb(240, 178, 142), rgb(210, 142, 110),  rgb(170, 110, 82),
    rgb(132, 80, 60),   rgb(100, 58, 42),   rgb(70, 40, 28),    rgb(44, 26, 18),
    rgb(255, 255, 255), rgb(222, 222, 222), rgb(187, 187, 187),  rgb(150, 150, 150),
    rgb(115, 115, 115), rgb(82, 82, 82),    rgb(52, 52, 52),     rgb(28, 28, 28),
    rgb(255, 245, 230), rgb(255, 228, 196), rgb(248, 200, 160),  rgb(228, 172, 132),
    rgb(200, 144, 108), rgb(168, 118, 88),  rgb(138, 94, 70),    rgb(110, 72, 54),
]

# Registry of built-in palettes
BUILTIN_PALETTES: dict[str, Palette] = {
    "pico8": PICO8,
    "pico-8": PICO8,
    "dawnbringer32": DAWNBRINGER_32,
    "dawnbringer-32": DAWNBRINGER_32,
    "db32": DAWNBRINGER_32,
    "endesga32": ENDESGA_32,
    "endesga-32": ENDESGA_32,
    "endesga64": ENDESGA_64,
    "endesga-64": ENDESGA_64,
}


# ===================================================================
# Palette loading
# ===================================================================

def load_palette(path: Union[str, Path]) -> Palette:
    """Load a palette from a file.

    Supported formats:
    - .json: List of hex strings or list of [r, g, b] arrays
    - .png: Extract unique non-transparent colors from image
    - .gpl: GIMP Palette format
    - .hex: One hex color per line

    Returns:
        List of RGBA color tuples.
    """
    p = Path(path)
    suffix = p.suffix.lower()

    if suffix == ".json":
        return _load_palette_json(p)
    elif suffix == ".png":
        return _load_palette_png(p)
    elif suffix == ".gpl":
        return _load_palette_gpl(p)
    elif suffix == ".hex":
        return _load_palette_hex(p)
    else:
        raise ValueError(f"Unsupported palette format: {suffix}")


def _load_palette_json(path: Path) -> Palette:
    """Load palette from a JSON file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    palette: Palette = []

    if isinstance(data, dict):
        # Support {"colors": [...]} format
        data = data.get("colors", data.get("palette", []))

    for entry in data:
        if isinstance(entry, str):
            palette.append(hex_to_rgba(entry))
        elif isinstance(entry, (list, tuple)):
            if len(entry) >= 4:
                palette.append(rgba(*entry[:4]))
            elif len(entry) >= 3:
                palette.append(rgb(*entry[:3]))
    return palette


def _load_palette_png(path: Path) -> Palette:
    """Extract palette from a PNG image (unique non-transparent colors)."""
    img = Image.open(path).convert("RGBA")
    return extract_palette(img)


def _load_palette_gpl(path: Path) -> Palette:
    """Load palette from a GIMP Palette (.gpl) file."""
    palette: Palette = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("GIMP") or line.startswith("Name:") or line.startswith("Columns:"):
            continue
        parts = line.split()
        if len(parts) >= 3:
            try:
                r, g, b = int(parts[0]), int(parts[1]), int(parts[2])
                palette.append(rgb(r, g, b))
            except ValueError:
                continue
    return palette


def _load_palette_hex(path: Path) -> Palette:
    """Load palette from a .hex file (one hex color per line)."""
    palette: Palette = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") and len(line) <= 1:
            continue
        if not line.startswith("#"):
            line = "#" + line
        try:
            palette.append(hex_to_rgba(line))
        except ValueError:
            continue
    return palette


def get_builtin_palette(name: str) -> Palette:
    """Get a built-in palette by name.

    Available: pico8, dawnbringer32, endesga32, endesga64
    """
    key = name.lower().replace(" ", "").replace("_", "")
    if key in BUILTIN_PALETTES:
        return BUILTIN_PALETTES[key]
    # Also try with hyphens
    key = name.lower().replace(" ", "-").replace("_", "-")
    if key in BUILTIN_PALETTES:
        return BUILTIN_PALETTES[key]
    available = sorted(set(BUILTIN_PALETTES.keys()))
    raise ValueError(f"Unknown palette '{name}'. Available: {available}")


# ===================================================================
# Palette saving
# ===================================================================

def save_palette(palette: Palette, path: Union[str, Path]) -> Path:
    """Save a palette to a file.

    Format is determined by file extension (.json, .gpl, .hex, .png).
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    suffix = p.suffix.lower()

    if suffix == ".json":
        return _save_palette_json(palette, p)
    elif suffix == ".gpl":
        return _save_palette_gpl(palette, p)
    elif suffix == ".hex":
        return _save_palette_hex(palette, p)
    elif suffix == ".png":
        return _save_palette_png(palette, p)
    else:
        raise ValueError(f"Unsupported save format: {suffix}")


def _save_palette_json(palette: Palette, path: Path) -> Path:
    """Save palette as JSON."""
    data = {
        "name": path.stem,
        "count": len(palette),
        "colors": [rgba_to_hex(c) for c in palette],
    }
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


def _save_palette_gpl(palette: Palette, path: Path) -> Path:
    """Save palette as GIMP Palette format."""
    lines = [
        "GIMP Palette",
        f"Name: {path.stem}",
        f"Columns: {min(16, len(palette))}",
        "#",
    ]
    for i, c in enumerate(palette):
        lines.append(f"{c[0]:3d} {c[1]:3d} {c[2]:3d}\tColor {i}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _save_palette_hex(palette: Palette, path: Path) -> Path:
    """Save palette as .hex file (one color per line, no # prefix)."""
    lines = [f"{c[0]:02x}{c[1]:02x}{c[2]:02x}" for c in palette]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _save_palette_png(palette: Palette, path: Path) -> Path:
    """Save palette as a 1-pixel-tall PNG strip."""
    n = len(palette)
    img = create_image(n, 1)
    for i, c in enumerate(palette):
        put_pixel(img, i, 0, c)
    save_png(img, path)
    return path


# ===================================================================
# Palette visualization
# ===================================================================

def visualize_palette(
    palette: Palette,
    swatch_size: int = 16,
    columns: int = 8,
    show_hex: bool = False,
    bg_color: Color = rgb(30, 30, 40),
) -> Image.Image:
    """Create a color swatch visualization of a palette.

    Args:
        palette: The palette to visualize.
        swatch_size: Size of each color swatch in pixels.
        columns: Number of swatches per row.
        show_hex: If True, add hex labels below swatches.
        bg_color: Background color.

    Returns:
        RGBA Image of the palette visualization.
    """
    n = len(palette)
    cols = min(columns, n)
    rows = math.ceil(n / cols)

    row_height = swatch_size + (12 if show_hex else 0)
    width = cols * swatch_size + (cols + 1) * 2
    height = rows * row_height + (rows + 1) * 2

    img = create_image(width, height, bg_color)

    for i, color in enumerate(palette):
        col = i % cols
        row = i // cols
        x = 2 + col * (swatch_size + 2)
        y = 2 + row * (row_height + 2)
        draw_filled_rect(img, x, y, swatch_size, swatch_size, color)

        if show_hex:
            hex_str = rgba_to_hex(color)
            draw_text(img, x, y + swatch_size + 1, hex_str, WHITE)

    return img


# ===================================================================
# Palette application
# ===================================================================

def apply_palette(img: Image.Image, palette: Palette) -> Image.Image:
    """Apply a palette to an image by snapping each pixel to the nearest color.

    Alias for snap_image_to_palette from pixel_artist.
    """
    return snap_image_to_palette(img, palette)


# ===================================================================
# Palette sorting
# ===================================================================

def sort_by_hue(palette: Palette) -> Palette:
    """Sort palette colors by hue."""
    def hue_key(c: Color) -> float:
        h, _, _ = colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)
        return h
    return sorted(palette, key=hue_key)


def sort_by_saturation(palette: Palette) -> Palette:
    """Sort palette colors by saturation."""
    def sat_key(c: Color) -> float:
        _, s, _ = colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)
        return s
    return sorted(palette, key=sat_key)


def sort_by_luminance(palette: Palette) -> Palette:
    """Sort palette colors by perceived luminance (dark to light)."""
    def lum_key(c: Color) -> float:
        return c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114
    return sorted(palette, key=lum_key)


def sort_by_value(palette: Palette) -> Palette:
    """Sort palette colors by HSV value (brightness)."""
    def val_key(c: Color) -> float:
        _, _, v = colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)
        return v
    return sorted(palette, key=val_key)


# ===================================================================
# Palette compliance checking
# ===================================================================

def check_palette_compliance(
    img: Image.Image, palette: Palette, tolerance: float = 0.0,
) -> dict:
    """Check if an image only uses colors from the given palette.

    Args:
        img: Image to check.
        palette: Allowed palette.
        tolerance: Maximum color distance for a color to be considered compliant.

    Returns:
        Dict with:
        - 'compliant': bool, True if all colors are within tolerance
        - 'total_pixels': int
        - 'compliant_pixels': int
        - 'non_compliant_pixels': int
        - 'non_compliant_colors': list of RGBA tuples that are out of palette
        - 'compliance_ratio': float (0.0 to 1.0)
    """
    img_rgba = img.convert("RGBA")
    pixels = img_rgba.load()
    w, h = img_rgba.size

    total = 0
    compliant_count = 0
    non_compliant: set[Color] = set()

    palette_set = set(palette)

    for y in range(h):
        for x in range(w):
            c = pixels[x, y]
            if c[3] == 0:
                continue  # Skip transparent pixels
            total += 1

            if c in palette_set:
                compliant_count += 1
            elif tolerance > 0:
                nearest = nearest_palette_color(c, palette)
                if color_distance(c, nearest) <= tolerance:
                    compliant_count += 1
                else:
                    non_compliant.add(c)
            else:
                non_compliant.add(c)

    return {
        "compliant": len(non_compliant) == 0,
        "total_pixels": total,
        "compliant_pixels": compliant_count,
        "non_compliant_pixels": total - compliant_count,
        "non_compliant_colors": sorted(non_compliant),
        "compliance_ratio": compliant_count / max(total, 1),
    }


# ===================================================================
# Color ramp generation
# ===================================================================

def create_ramp(
    base_color: Color,
    steps: int = 5,
    hue_shift: float = 0.02,
) -> Palette:
    """Generate a color ramp from dark to light with hue shift.

    Alias for generate_color_ramp from pixel_artist, exposed in palette context.
    """
    return generate_color_ramp(base_color, steps, hue_shift)


def create_ramp_between(
    color_a: Color,
    color_b: Color,
    steps: int = 5,
) -> Palette:
    """Generate a gradient ramp between two colors."""
    ramp: Palette = []
    for i in range(steps):
        t = i / max(steps - 1, 1)
        ramp.append(rgba(
            int(color_a[0] + (color_b[0] - color_a[0]) * t),
            int(color_a[1] + (color_b[1] - color_a[1]) * t),
            int(color_a[2] + (color_b[2] - color_a[2]) * t),
            int(color_a[3] + (color_b[3] - color_a[3]) * t),
        ))
    return ramp


def create_complementary_palette(
    base_color: Color, steps_per_ramp: int = 5,
) -> Palette:
    """Generate a palette with complementary color ramps.

    Creates two ramps: one from the base color and one from its complement.
    """
    r, g, b, a = base_color
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    comp_h = (h + 0.5) % 1.0
    cr, cg, cb = colorsys.hsv_to_rgb(comp_h, s, v)
    comp_color = rgba(int(cr * 255), int(cg * 255), int(cb * 255), a)

    ramp_a = create_ramp(base_color, steps_per_ramp)
    ramp_b = create_ramp(comp_color, steps_per_ramp)
    return ramp_a + ramp_b


# ===================================================================
# Demo
# ===================================================================

if __name__ == "__main__":
    print("palette_manager.py - Palette Tools")
    print("=" * 50)

    out_dir = Path(__file__).parent / "output"

    # Visualize built-in palettes
    for name, palette in [
        ("pico8", PICO8),
        ("dawnbringer32", DAWNBRINGER_32),
        ("endesga32", ENDESGA_32),
    ]:
        swatch = visualize_palette(palette, swatch_size=16, columns=8)
        save_png(scale_nearest(swatch, 2), out_dir / f"palette_{name}_swatch.png")
        print(f"  {name}: {len(palette)} colors")

    # Endesga 64 (larger)
    swatch64 = visualize_palette(ENDESGA_64, swatch_size=12, columns=16)
    save_png(scale_nearest(swatch64, 2), out_dir / "palette_endesga64_swatch.png")
    print(f"  endesga64: {len(ENDESGA_64)} colors")

    # Save in multiple formats
    save_palette(PICO8, out_dir / "pico8.json")
    save_palette(PICO8, out_dir / "pico8.gpl")
    save_palette(PICO8, out_dir / "pico8.hex")
    save_palette(PICO8, out_dir / "pico8_strip.png")
    print("  PICO-8 saved in .json, .gpl, .hex, .png formats")

    # Color ramp generation
    ramp = create_ramp(rgb(100, 60, 180), steps=7, hue_shift=0.03)
    ramp_img = visualize_palette(ramp, swatch_size=16, columns=7)
    save_png(scale_nearest(ramp_img, 4), out_dir / "color_ramp_purple.png")

    # Complementary palette
    comp = create_complementary_palette(rgb(80, 150, 200), steps_per_ramp=5)
    comp_img = visualize_palette(comp, swatch_size=16, columns=5)
    save_png(scale_nearest(comp_img, 4), out_dir / "complementary_palette.png")

    # Sorted palettes
    sorted_hue = sort_by_hue(ENDESGA_32)
    sorted_lum = sort_by_luminance(ENDESGA_32)
    save_png(
        scale_nearest(visualize_palette(sorted_hue, 12, 8), 2),
        out_dir / "endesga32_sorted_hue.png",
    )
    save_png(
        scale_nearest(visualize_palette(sorted_lum, 12, 8), 2),
        out_dir / "endesga32_sorted_luminance.png",
    )
    print("  Endesga 32 sorted by hue and luminance")

    # Compliance check demo
    from pixel_artist import draw_circle, draw_filled_rect as dfr
    test_img = create_image(16, 16)
    dfr(test_img, 0, 0, 16, 16, PICO8[3])
    draw_circle(test_img, 8, 8, 4, PICO8[8], fill_color=PICO8[9])
    # Add a non-palette color
    put_pixel(test_img, 7, 7, rgb(123, 45, 67))

    result = check_palette_compliance(test_img, PICO8)
    print(f"\n  Compliance check (PICO-8):")
    print(f"    Compliant: {result['compliant']}")
    print(f"    Ratio: {result['compliance_ratio']:.1%}")
    print(f"    Non-compliant colors: {len(result['non_compliant_colors'])}")

    print(f"\nAll palette outputs saved to {out_dir}")
