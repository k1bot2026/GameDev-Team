"""
sprite_builder.py - Character Sprite Builder

Build pixel-art characters from modular components (head, body, arms, legs).
Supports different proportions, outline generation, shadow/highlight layers,
mirroring, and sprite sheet export.

Requirements: Pillow, pixel_artist.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Sequence

from PIL import Image

from pixel_artist import (
    BLACK,
    Color,
    Coord,
    Palette,
    TRANSPARENT,
    apply_highlight,
    apply_shadow,
    composite,
    create_image,
    darken,
    draw_circle,
    draw_filled_rect,
    flip_horizontal,
    generate_outline,
    lighten,
    put_pixel,
    rgba,
    rgb,
    save_png,
    save_sprite_sheet,
    scale_nearest,
    stamp,
)

# ---------------------------------------------------------------------------
# Data classes for sprite components
# ---------------------------------------------------------------------------

@dataclass
class SpriteColors:
    """Color scheme for a character sprite."""
    skin: Color = rgb(255, 206, 150)
    skin_shadow: Color = rgb(220, 170, 120)
    hair: Color = rgb(80, 50, 30)
    eyes: Color = rgb(40, 40, 60)
    shirt: Color = rgb(80, 130, 200)
    shirt_shadow: Color = rgb(55, 95, 155)
    pants: Color = rgb(60, 80, 140)
    pants_shadow: Color = rgb(40, 55, 100)
    shoes: Color = rgb(70, 50, 40)
    outline: Color = rgb(34, 32, 52)

    @classmethod
    def from_palette(cls, palette: Palette) -> "SpriteColors":
        """Create a SpriteColors from a palette by assigning roles to colors.

        Expects at least 6 colors. Uses simple brightness-based assignment.
        """
        if len(palette) < 6:
            raise ValueError("Need at least 6 palette colors")
        sorted_by_brightness = sorted(
            palette, key=lambda c: c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114
        )
        return cls(
            outline=sorted_by_brightness[0],
            shoes=sorted_by_brightness[1],
            hair=sorted_by_brightness[2],
            pants=sorted_by_brightness[3],
            shirt=sorted_by_brightness[4],
            skin=sorted_by_brightness[-1],
            skin_shadow=darken(sorted_by_brightness[-1], 0.2),
            shirt_shadow=darken(sorted_by_brightness[4], 0.2),
            pants_shadow=darken(sorted_by_brightness[3], 0.2),
            eyes=sorted_by_brightness[0],
        )


@dataclass
class ComponentDef:
    """Definition for a single sprite component (head, body, arm, leg).

    *pixels* maps (x, y) offsets relative to component origin to colors.
    *anchor* is the attachment point for connecting to other components.
    """
    name: str
    width: int
    height: int
    pixels: dict[Coord, Color] = field(default_factory=dict)
    anchor: Coord = (0, 0)

    def to_image(self) -> Image.Image:
        """Render this component to an RGBA image."""
        img = create_image(self.width, self.height)
        for (x, y), color in self.pixels.items():
            put_pixel(img, x, y, color)
        return img


@dataclass
class SpriteSpec:
    """Full specification for a character sprite."""
    proportion: str = "2-head"  # "2-head", "3-head", "chibi"
    head: Optional[ComponentDef] = None
    body: Optional[ComponentDef] = None
    left_arm: Optional[ComponentDef] = None
    right_arm: Optional[ComponentDef] = None
    left_leg: Optional[ComponentDef] = None
    right_leg: Optional[ComponentDef] = None
    extras: list[ComponentDef] = field(default_factory=list)

    # Positioning offsets relative to the sprite canvas
    head_offset: Coord = (0, 0)
    body_offset: Coord = (0, 0)
    left_arm_offset: Coord = (0, 0)
    right_arm_offset: Coord = (0, 0)
    left_leg_offset: Coord = (0, 0)
    right_leg_offset: Coord = (0, 0)


# ===================================================================
# Built-in component generators
# ===================================================================

def make_head_2head(colors: SpriteColors) -> ComponentDef:
    """Generate a 2-head-tall proportion head (8x8 pixels)."""
    pixels: dict[Coord, Color] = {}
    # Head fill (6x6 centered)
    for y in range(1, 7):
        for x in range(1, 7):
            pixels[(x, y)] = colors.skin
    # Top row (narrower)
    for x in range(2, 6):
        pixels[(x, 0)] = colors.skin
    # Bottom row
    for x in range(2, 6):
        pixels[(x, 7)] = colors.skin
    # Hair on top rows
    for x in range(1, 7):
        pixels[(x, 0)] = colors.hair
        pixels[(x, 1)] = colors.hair
    pixels[(1, 2)] = colors.hair
    pixels[(6, 2)] = colors.hair
    # Eyes
    pixels[(2, 4)] = colors.eyes
    pixels[(5, 4)] = colors.eyes
    # Skin shadow on bottom
    for x in range(2, 6):
        pixels[(x, 6)] = colors.skin_shadow
    return ComponentDef("head", 8, 8, pixels, anchor=(4, 7))


def make_body_2head(colors: SpriteColors) -> ComponentDef:
    """Generate a 2-head-tall proportion body/torso (8x5 pixels)."""
    pixels: dict[Coord, Color] = {}
    for y in range(5):
        for x in range(1, 7):
            pixels[(x, y)] = colors.shirt
    # Shadow on lower rows
    for x in range(1, 7):
        pixels[(x, 3)] = colors.shirt_shadow
        pixels[(x, 4)] = colors.shirt_shadow
    return ComponentDef("body", 8, 5, pixels, anchor=(4, 0))


def make_arm_2head(colors: SpriteColors, side: str = "left") -> ComponentDef:
    """Generate a 2-head-tall proportion arm (2x5 pixels)."""
    pixels: dict[Coord, Color] = {}
    for y in range(4):
        pixels[(0, y)] = colors.shirt
        pixels[(1, y)] = colors.shirt_shadow if y > 1 else colors.shirt
    # Hand
    pixels[(0, 4)] = colors.skin
    pixels[(1, 4)] = colors.skin_shadow
    return ComponentDef(f"{side}_arm", 2, 5, pixels, anchor=(0, 0))


def make_leg_2head(colors: SpriteColors, side: str = "left") -> ComponentDef:
    """Generate a 2-head-tall proportion leg (3x4 pixels)."""
    pixels: dict[Coord, Color] = {}
    for y in range(2):
        for x in range(3):
            pixels[(x, y)] = colors.pants
    for y in range(2, 3):
        for x in range(3):
            pixels[(x, y)] = colors.pants_shadow
    # Shoe
    for x in range(3):
        pixels[(x, 3)] = colors.shoes
    return ComponentDef(f"{side}_leg", 3, 4, pixels, anchor=(1, 0))


def make_head_3head(colors: SpriteColors) -> ComponentDef:
    """Generate a 3-head-tall proportion head (8x8 pixels)."""
    pixels: dict[Coord, Color] = {}
    for y in range(1, 7):
        for x in range(1, 7):
            pixels[(x, y)] = colors.skin
    for x in range(2, 6):
        pixels[(x, 0)] = colors.skin
        pixels[(x, 7)] = colors.skin
    # Hair
    for x in range(1, 7):
        pixels[(x, 0)] = colors.hair
        pixels[(x, 1)] = colors.hair
    pixels[(1, 2)] = colors.hair
    pixels[(6, 2)] = colors.hair
    # Eyes
    pixels[(2, 4)] = colors.eyes
    pixels[(5, 4)] = colors.eyes
    # Mouth
    pixels[(3, 5)] = colors.skin_shadow
    pixels[(4, 5)] = colors.skin_shadow
    # Skin shadow
    for x in range(2, 6):
        pixels[(x, 6)] = colors.skin_shadow
    return ComponentDef("head", 8, 8, pixels, anchor=(4, 7))


def make_body_3head(colors: SpriteColors) -> ComponentDef:
    """Generate a 3-head-tall proportion body/torso (8x8 pixels)."""
    pixels: dict[Coord, Color] = {}
    for y in range(8):
        for x in range(1, 7):
            pixels[(x, y)] = colors.shirt
    # Shadow on lower portion
    for y in range(5, 8):
        for x in range(1, 7):
            pixels[(x, y)] = colors.shirt_shadow
    return ComponentDef("body", 8, 8, pixels, anchor=(4, 0))


def make_arm_3head(colors: SpriteColors, side: str = "left") -> ComponentDef:
    """Generate a 3-head-tall proportion arm (2x8 pixels)."""
    pixels: dict[Coord, Color] = {}
    for y in range(6):
        pixels[(0, y)] = colors.shirt
        pixels[(1, y)] = colors.shirt_shadow if y > 2 else colors.shirt
    # Forearm / hand
    pixels[(0, 6)] = colors.skin
    pixels[(1, 6)] = colors.skin
    pixels[(0, 7)] = colors.skin
    pixels[(1, 7)] = colors.skin_shadow
    return ComponentDef(f"{side}_arm", 2, 8, pixels, anchor=(0, 0))


def make_leg_3head(colors: SpriteColors, side: str = "left") -> ComponentDef:
    """Generate a 3-head-tall proportion leg (3x6 pixels)."""
    pixels: dict[Coord, Color] = {}
    for y in range(3):
        for x in range(3):
            pixels[(x, y)] = colors.pants
    for y in range(3, 5):
        for x in range(3):
            pixels[(x, y)] = colors.pants_shadow
    # Shoe
    for x in range(3):
        pixels[(x, 5)] = colors.shoes
    return ComponentDef(f"{side}_leg", 3, 6, pixels, anchor=(1, 0))


# ===================================================================
# Sprite builder class
# ===================================================================

class SpriteBuilder:
    """Assemble a character sprite from components and apply post-processing."""

    def __init__(
        self,
        canvas_width: int = 16,
        canvas_height: int = 16,
        colors: Optional[SpriteColors] = None,
    ) -> None:
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        self.colors = colors or SpriteColors()
        self.spec: Optional[SpriteSpec] = None
        self._components: list[tuple[ComponentDef, int, int]] = []

    def build_character_2head(self) -> "SpriteBuilder":
        """Build a standard 2-head-tall character using default generators."""
        c = self.colors
        head = make_head_2head(c)
        body = make_body_2head(c)
        l_arm = make_arm_2head(c, "left")
        r_arm = make_arm_2head(c, "right")
        l_leg = make_leg_2head(c, "left")
        r_leg = make_leg_2head(c, "right")

        cx = self.canvas_width // 2
        # Position from top: head then body then legs
        head_x = cx - head.width // 2
        head_y = 0
        body_x = cx - body.width // 2
        body_y = head_y + head.height - 1
        la_x = body_x - l_arm.width
        la_y = body_y
        ra_x = body_x + body.width
        ra_y = body_y
        ll_x = body_x + 1
        ll_y = body_y + body.height
        rl_x = body_x + body.width - r_leg.width - 1
        rl_y = body_y + body.height

        self._components = [
            (l_arm, la_x, la_y),
            (r_arm, ra_x, ra_y),
            (l_leg, ll_x, ll_y),
            (r_leg, rl_x, rl_y),
            (body, body_x, body_y),
            (head, head_x, head_y),
        ]
        return self

    def build_character_3head(self) -> "SpriteBuilder":
        """Build a standard 3-head-tall character. Uses a 24x24 canvas."""
        self.canvas_width = 24
        self.canvas_height = 24
        c = self.colors
        head = make_head_3head(c)
        body = make_body_3head(c)
        l_arm = make_arm_3head(c, "left")
        r_arm = make_arm_3head(c, "right")
        l_leg = make_leg_3head(c, "left")
        r_leg = make_leg_3head(c, "right")

        cx = self.canvas_width // 2
        head_x = cx - head.width // 2
        head_y = 0
        body_x = cx - body.width // 2
        body_y = head_y + head.height - 1
        la_x = body_x - l_arm.width
        la_y = body_y
        ra_x = body_x + body.width
        ra_y = body_y
        ll_x = body_x + 1
        ll_y = body_y + body.height
        rl_x = body_x + body.width - r_leg.width - 1
        rl_y = body_y + body.height

        self._components = [
            (l_arm, la_x, la_y),
            (r_arm, ra_x, ra_y),
            (l_leg, ll_x, ll_y),
            (r_leg, rl_x, rl_y),
            (body, body_x, body_y),
            (head, head_x, head_y),
        ]
        return self

    def add_component(self, comp: ComponentDef, x: int, y: int) -> "SpriteBuilder":
        """Manually add a component at a specific position."""
        self._components.append((comp, x, y))
        return self

    def render(self) -> Image.Image:
        """Render all components onto the canvas and return the image."""
        canvas = create_image(self.canvas_width, self.canvas_height)
        for comp, x, y in self._components:
            comp_img = comp.to_image()
            stamp(canvas, comp_img, x, y)
        return canvas

    def render_with_outline(
        self, outline_color: Optional[Color] = None, outer_only: bool = True,
    ) -> Image.Image:
        """Render and apply outline."""
        base = self.render()
        oc = outline_color or self.colors.outline
        return generate_outline(base, oc, outer_only)

    def render_with_shading(
        self,
        outline: bool = True,
        shadow_dir: str = "bottom",
        highlight_dir: str = "top",
        shadow_amount: float = 0.25,
        highlight_amount: float = 0.2,
    ) -> Image.Image:
        """Render with shadow, highlight, and optional outline."""
        base = self.render()
        base = apply_shadow(base, shadow_dir, amount=shadow_amount)
        base = apply_highlight(base, highlight_dir, amount=highlight_amount)
        if outline:
            base = generate_outline(base, self.colors.outline)
        return base

    def render_mirrored(self) -> Image.Image:
        """Render and flip horizontally (e.g., facing other direction)."""
        return flip_horizontal(self.render())


# ===================================================================
# Sprite sheet export helpers
# ===================================================================

def export_character_sheet(
    builder: SpriteBuilder,
    path: Path,
    include_outline: bool = True,
    include_mirrored: bool = True,
    include_shaded: bool = True,
    scale: int = 1,
) -> Path:
    """Export a character as a sprite sheet with variants.

    Creates one row per variant:
    - Row 0: base sprite
    - Row 1: outlined (if include_outline)
    - Row 2: shaded (if include_shaded)
    - Right half: mirrored versions (if include_mirrored)
    """
    frames: list[Image.Image] = []

    base = builder.render()
    frames.append(base)

    if include_outline:
        frames.append(builder.render_with_outline())

    if include_shaded:
        frames.append(builder.render_with_shading())

    if include_mirrored:
        mirrored_frames = [flip_horizontal(f) for f in frames[:]]
        frames.extend(mirrored_frames)

    if scale > 1:
        frames = [scale_nearest(f, scale) for f in frames]

    cols = 3 if include_mirrored else 1
    path_out, metadata = save_sprite_sheet(
        frames, path, columns=max(len(frames) // 2 if include_mirrored else len(frames), 1)
    )
    return path_out


# ===================================================================
# Convenience function: quick character
# ===================================================================

def quick_character(
    proportion: str = "2-head",
    colors: Optional[SpriteColors] = None,
    outline: bool = True,
    shading: bool = True,
) -> Image.Image:
    """Generate a character sprite in one call.

    Args:
        proportion: '2-head' or '3-head'.
        colors: Custom SpriteColors or None for defaults.
        outline: Whether to add outline.
        shading: Whether to add shadow/highlight.

    Returns:
        RGBA Image of the character.
    """
    c = colors or SpriteColors()

    if proportion == "3-head":
        builder = SpriteBuilder(24, 24, c).build_character_3head()
    else:
        builder = SpriteBuilder(16, 16, c).build_character_2head()

    if shading:
        return builder.render_with_shading(outline=outline)
    elif outline:
        return builder.render_with_outline()
    else:
        return builder.render()


# ===================================================================
# Demo
# ===================================================================

if __name__ == "__main__":
    print("sprite_builder.py - Character Sprite Builder")
    print("=" * 50)

    out_dir = Path(__file__).parent / "output"

    # 2-head character with default colors
    char_2h = quick_character("2-head", outline=True, shading=True)
    save_png(char_2h, out_dir / "char_2head.png")
    save_png(scale_nearest(char_2h, 8), out_dir / "char_2head_8x.png")

    # 3-head character
    char_3h = quick_character("3-head", outline=True, shading=True)
    save_png(char_3h, out_dir / "char_3head.png")
    save_png(scale_nearest(char_3h, 8), out_dir / "char_3head_8x.png")

    # Custom colors
    red_knight = SpriteColors(
        skin=rgb(240, 200, 160),
        skin_shadow=rgb(200, 160, 120),
        hair=rgb(30, 30, 30),
        eyes=rgb(20, 20, 40),
        shirt=rgb(180, 50, 50),
        shirt_shadow=rgb(130, 30, 30),
        pants=rgb(60, 60, 70),
        pants_shadow=rgb(40, 40, 50),
        shoes=rgb(80, 50, 30),
        outline=rgb(20, 15, 25),
    )
    knight = quick_character("2-head", colors=red_knight)
    save_png(scale_nearest(knight, 8), out_dir / "red_knight_8x.png")

    # Mirrored version
    knight_mirror = flip_horizontal(knight)
    save_png(scale_nearest(knight_mirror, 8), out_dir / "red_knight_mirror_8x.png")

    # Export character sheet
    builder = SpriteBuilder(16, 16, red_knight).build_character_2head()
    sheet_path = export_character_sheet(builder, out_dir / "knight_sheet.png", scale=1)

    print(f"Character sprites saved to {out_dir}")
    print(f"  - char_2head.png / char_2head_8x.png")
    print(f"  - char_3head.png / char_3head_8x.png")
    print(f"  - red_knight_8x.png / red_knight_mirror_8x.png")
    print(f"  - knight_sheet.png")
