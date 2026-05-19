"""
animation_gen.py - Animation Frame Generator

Generate common pixel-art animation cycles programmatically:
- Walk cycle (bob + leg alternation)
- Idle animation (breathing / subtle bob)
- Attack swing
- Jump arc
- Death / hit reaction
- Frame interpolation helpers
- Sprite sheet export with configurable columns

Requirements: Pillow, pixel_artist.py, sprite_builder.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence

from PIL import Image

from pixel_artist import (
    Color,
    TRANSPARENT,
    composite,
    create_image,
    flip_horizontal,
    generate_outline,
    put_pixel,
    get_pixel,
    save_png,
    save_sprite_sheet,
    scale_nearest,
    stamp,
    rgba,
    rgb,
)
from sprite_builder import SpriteBuilder, SpriteColors, quick_character


# ===================================================================
# Frame interpolation helpers
# ===================================================================

def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolation between a and b."""
    return a + (b - a) * t


def ease_in_out(t: float) -> float:
    """Smooth ease-in-out curve (cubic)."""
    if t < 0.5:
        return 4 * t * t * t
    return 1 - (-2 * t + 2) ** 3 / 2


def ease_out(t: float) -> float:
    """Ease-out curve (decelerate)."""
    return 1 - (1 - t) ** 3


def ease_in(t: float) -> float:
    """Ease-in curve (accelerate)."""
    return t ** 3


def interpolate_frames(
    frame_a: Image.Image, frame_b: Image.Image, steps: int = 3
) -> list[Image.Image]:
    """Generate intermediate frames between two images via per-pixel alpha blending.

    Returns *steps* intermediate frames (not including the originals).
    Useful for smoothing transitions between key frames.
    """
    if frame_a.size != frame_b.size:
        raise ValueError("Frames must be the same size for interpolation")
    results: list[Image.Image] = []
    w, h = frame_a.size
    px_a = frame_a.load()
    px_b = frame_b.load()
    for step in range(1, steps + 1):
        t = step / (steps + 1)
        interp = create_image(w, h)
        px_out = interp.load()
        for y in range(h):
            for x in range(w):
                ca = px_a[x, y]
                cb = px_b[x, y]
                px_out[x, y] = (
                    int(ca[0] + (cb[0] - ca[0]) * t),
                    int(ca[1] + (cb[1] - ca[1]) * t),
                    int(ca[2] + (cb[2] - ca[2]) * t),
                    int(ca[3] + (cb[3] - ca[3]) * t),
                )
        results.append(interp)
    return results


def shift_image(img: Image.Image, dx: int, dy: int) -> Image.Image:
    """Return a copy of *img* shifted by (dx, dy) pixels. Wraps to transparent."""
    result = create_image(img.width, img.height)
    result.paste(img, (dx, dy))
    return result


def squash_stretch(
    img: Image.Image, sx: float, sy: float
) -> Image.Image:
    """Apply squash-and-stretch to a sprite.

    *sx* and *sy* are scale multipliers (e.g., 1.2 = 20% wider).
    The result is centered in the original canvas size.
    """
    w, h = img.size
    new_w = max(1, int(w * sx))
    new_h = max(1, int(h * sy))
    stretched = img.resize((new_w, new_h), Image.NEAREST)
    result = create_image(w, h)
    ox = (w - new_w) // 2
    oy = h - new_h  # Anchor at bottom
    stamp(result, stretched, ox, oy)
    return result


# ===================================================================
# Animation generators
# ===================================================================

@dataclass
class AnimationConfig:
    """Configuration shared across animation generators."""
    frame_count: int = 4
    canvas_width: int = 16
    canvas_height: int = 16
    add_outline: bool = True
    outline_color: Color = rgba(34, 32, 52, 255)


def generate_walk_cycle(
    base_sprite: Image.Image,
    config: Optional[AnimationConfig] = None,
) -> list[Image.Image]:
    """Generate a walk cycle animation.

    Creates *config.frame_count* frames with:
    - Vertical bob (1-2 px up/down)
    - Leg movement simulation by masking lower rows

    Args:
        base_sprite: The standing pose sprite (RGBA).
        config: Animation settings.

    Returns:
        List of animation frames.
    """
    cfg = config or AnimationConfig(frame_count=6)
    frames: list[Image.Image] = []
    w, h = base_sprite.size
    half = cfg.frame_count // 2

    for i in range(cfg.frame_count):
        t = i / cfg.frame_count
        # Vertical bob: sine wave, 1 pixel amplitude
        bob_y = round(math.sin(t * 2 * math.pi) * 1)
        frame = create_image(w, h)

        # Shift the whole sprite up/down for the bob
        shifted = shift_image(base_sprite, 0, bob_y)

        # Simulate leg movement by slightly shifting the lower portion
        leg_shift = round(math.sin(t * 2 * math.pi) * 1)
        src = shifted.load()
        dst = frame.load()
        leg_top = int(h * 0.7)  # Bottom 30% is legs

        for y in range(h):
            for x in range(w):
                if y < leg_top:
                    dst[x, y] = src[x, y]
                else:
                    # Alternate legs: left half shifts one way, right half the other
                    mid = w // 2
                    if x < mid:
                        sx = x + leg_shift
                    else:
                        sx = x - leg_shift
                    if 0 <= sx < w:
                        dst[x, y] = src[sx, y]

        frames.append(frame)

    return frames


def generate_idle_animation(
    base_sprite: Image.Image,
    config: Optional[AnimationConfig] = None,
) -> list[Image.Image]:
    """Generate an idle / breathing animation.

    Subtle vertical bob with slight squash-and-stretch.

    Args:
        base_sprite: The standing pose sprite (RGBA).
        config: Animation settings.

    Returns:
        List of animation frames.
    """
    cfg = config or AnimationConfig(frame_count=4)
    frames: list[Image.Image] = []

    for i in range(cfg.frame_count):
        t = i / cfg.frame_count
        # Gentle breathing sine
        breath = math.sin(t * 2 * math.pi)
        # Very subtle bob: 0 or 1 pixel
        bob_y = round(breath * 0.5)
        # Slight squash-stretch for breathing
        sx = 1.0 + breath * 0.02
        sy = 1.0 - breath * 0.02
        frame = squash_stretch(base_sprite, sx, sy)
        frame = shift_image(frame, 0, bob_y)
        frames.append(frame)

    return frames


def generate_attack_animation(
    base_sprite: Image.Image,
    config: Optional[AnimationConfig] = None,
) -> list[Image.Image]:
    """Generate an attack swing animation.

    Phases: wind-up, swing forward, hold, recover.

    Args:
        base_sprite: The standing pose sprite (RGBA).
        config: Animation settings.

    Returns:
        List of animation frames.
    """
    cfg = config or AnimationConfig(frame_count=6)
    frames: list[Image.Image] = []
    n = cfg.frame_count
    w, h = base_sprite.size

    for i in range(n):
        t = i / max(n - 1, 1)
        if t < 0.2:
            # Wind-up: lean back slightly
            phase_t = t / 0.2
            dx = round(-1 * ease_in(phase_t))
            sy = 1.0 + 0.03 * ease_in(phase_t)
            sx = 1.0 - 0.02 * ease_in(phase_t)
        elif t < 0.5:
            # Swing forward
            phase_t = (t - 0.2) / 0.3
            dx = round(2 * ease_out(phase_t))
            sy = 1.0 - 0.04 * ease_out(phase_t)
            sx = 1.0 + 0.03 * ease_out(phase_t)
        elif t < 0.7:
            # Hold / impact
            dx = 2
            sy = 0.96
            sx = 1.03
        else:
            # Recover
            phase_t = (t - 0.7) / 0.3
            dx = round(2 * (1 - ease_in_out(phase_t)))
            sy = lerp(0.96, 1.0, ease_in_out(phase_t))
            sx = lerp(1.03, 1.0, ease_in_out(phase_t))

        frame = squash_stretch(base_sprite, sx, sy)
        frame = shift_image(frame, dx, 0)
        frames.append(frame)

    return frames


def generate_jump_animation(
    base_sprite: Image.Image,
    config: Optional[AnimationConfig] = None,
    jump_height: int = 4,
) -> list[Image.Image]:
    """Generate a jump arc animation.

    Phases: crouch, ascend, peak, descend, land.

    Args:
        base_sprite: The standing pose sprite (RGBA).
        config: Animation settings.
        jump_height: Maximum pixel height of the jump.

    Returns:
        List of animation frames.
    """
    cfg = config or AnimationConfig(frame_count=8)
    frames: list[Image.Image] = []
    n = cfg.frame_count

    for i in range(n):
        t = i / max(n - 1, 1)
        if t < 0.15:
            # Crouch (anticipation)
            phase_t = t / 0.15
            dy = round(1 * ease_in(phase_t))
            sx = 1.05
            sy = 0.92
        elif t < 0.5:
            # Ascend
            phase_t = (t - 0.15) / 0.35
            dy = round(-jump_height * ease_out(phase_t))
            sx = 0.95
            sy = 1.08
        elif t < 0.55:
            # Peak
            dy = -jump_height
            sx = 1.0
            sy = 1.0
        elif t < 0.85:
            # Descend
            phase_t = (t - 0.55) / 0.30
            dy = round(-jump_height * (1 - ease_in(phase_t)))
            sx = 0.95
            sy = 1.08
        else:
            # Land (settle)
            phase_t = (t - 0.85) / 0.15
            dy = round(1 * (1 - ease_out(phase_t)))
            sx = lerp(1.06, 1.0, ease_out(phase_t))
            sy = lerp(0.93, 1.0, ease_out(phase_t))

        frame = squash_stretch(base_sprite, sx, sy)
        frame = shift_image(frame, 0, dy)
        frames.append(frame)

    return frames


def generate_death_animation(
    base_sprite: Image.Image,
    config: Optional[AnimationConfig] = None,
) -> list[Image.Image]:
    """Generate a death / hit reaction animation.

    Phases: hit flash, knockback, fall, fade.

    Args:
        base_sprite: The standing pose sprite (RGBA).
        config: Animation settings.

    Returns:
        List of animation frames.
    """
    cfg = config or AnimationConfig(frame_count=8)
    frames: list[Image.Image] = []
    n = cfg.frame_count
    w, h = base_sprite.size

    for i in range(n):
        t = i / max(n - 1, 1)

        if t < 0.15:
            # Hit flash - brighten entire sprite
            frame = base_sprite.copy()
            px = frame.load()
            for y_pos in range(h):
                for x_pos in range(w):
                    r, g, b, a = px[x_pos, y_pos]
                    if a > 0:
                        px[x_pos, y_pos] = (
                            min(255, r + 100),
                            min(255, g + 100),
                            min(255, b + 100),
                            a,
                        )
        elif t < 0.4:
            # Knockback
            phase_t = (t - 0.15) / 0.25
            dx = round(-2 * ease_out(phase_t))
            frame = shift_image(base_sprite, dx, 0)
        elif t < 0.7:
            # Fall down
            phase_t = (t - 0.4) / 0.3
            dy = round(3 * ease_in(phase_t))
            # Rotate by squashing horizontally
            sx = lerp(1.0, 1.4, ease_in(phase_t))
            sy = lerp(1.0, 0.5, ease_in(phase_t))
            frame = squash_stretch(base_sprite, sx, sy)
            frame = shift_image(frame, -2, dy)
        else:
            # Fade out
            phase_t = (t - 0.7) / 0.3
            alpha_mult = max(0.0, 1.0 - ease_in_out(phase_t))
            sx, sy = 1.4, 0.5
            frame = squash_stretch(base_sprite, sx, sy)
            frame = shift_image(frame, -2, 3)
            # Apply alpha fade
            px = frame.load()
            for y_pos in range(h):
                for x_pos in range(w):
                    r, g, b, a = px[x_pos, y_pos]
                    if a > 0:
                        px[x_pos, y_pos] = (r, g, b, int(a * alpha_mult))

        frames.append(frame)

    return frames


def generate_hit_reaction(
    base_sprite: Image.Image,
    config: Optional[AnimationConfig] = None,
) -> list[Image.Image]:
    """Generate a short hit-reaction (flinch) animation.

    Flash white, shake, then recover.
    """
    cfg = config or AnimationConfig(frame_count=4)
    frames: list[Image.Image] = []
    n = cfg.frame_count
    w, h = base_sprite.size

    for i in range(n):
        t = i / max(n - 1, 1)
        if t < 0.25:
            # Flash
            frame = base_sprite.copy()
            px = frame.load()
            for y_pos in range(h):
                for x_pos in range(w):
                    r, g, b, a = px[x_pos, y_pos]
                    if a > 0:
                        px[x_pos, y_pos] = (
                            min(255, r + 80),
                            min(255, g + 80),
                            min(255, b + 80),
                            a,
                        )
        elif t < 0.5:
            # Shake left
            frame = shift_image(base_sprite, -1, 0)
        elif t < 0.75:
            # Shake right
            frame = shift_image(base_sprite, 1, 0)
        else:
            # Recover
            frame = base_sprite.copy()
        frames.append(frame)

    return frames


# ===================================================================
# Export helpers
# ===================================================================

def export_animation(
    frames: list[Image.Image],
    path: Path,
    columns: int = 0,
    scale: int = 1,
    padding: int = 0,
) -> tuple[Path, dict]:
    """Export animation frames as a sprite sheet.

    Args:
        frames: List of RGBA frames.
        path: Output path for the PNG.
        columns: Columns in sheet (0 = all in one row).
        scale: Nearest-neighbor scale factor.
        padding: Pixel padding between frames.

    Returns:
        Tuple of (output Path, metadata dict).
    """
    if scale > 1:
        frames = [scale_nearest(f, scale) for f in frames]
    return save_sprite_sheet(frames, path, columns=columns, padding=padding)


# ===================================================================
# Demo
# ===================================================================

if __name__ == "__main__":
    print("animation_gen.py - Animation Frame Generator")
    print("=" * 50)

    out_dir = Path(__file__).parent / "output"

    # Create a base character
    char = quick_character("2-head", outline=True, shading=True)

    # Walk cycle
    walk_frames = generate_walk_cycle(char, AnimationConfig(frame_count=6))
    path, meta = export_animation(walk_frames, out_dir / "anim_walk.png", columns=6, scale=4)
    print(f"Walk cycle: {path} ({meta['frame_count']} frames)")

    # Idle
    idle_frames = generate_idle_animation(char, AnimationConfig(frame_count=4))
    path, meta = export_animation(idle_frames, out_dir / "anim_idle.png", columns=4, scale=4)
    print(f"Idle: {path} ({meta['frame_count']} frames)")

    # Attack
    attack_frames = generate_attack_animation(char, AnimationConfig(frame_count=6))
    path, meta = export_animation(attack_frames, out_dir / "anim_attack.png", columns=6, scale=4)
    print(f"Attack: {path} ({meta['frame_count']} frames)")

    # Jump
    jump_frames = generate_jump_animation(char, AnimationConfig(frame_count=8))
    path, meta = export_animation(jump_frames, out_dir / "anim_jump.png", columns=8, scale=4)
    print(f"Jump: {path} ({meta['frame_count']} frames)")

    # Death
    death_frames = generate_death_animation(char, AnimationConfig(frame_count=8))
    path, meta = export_animation(death_frames, out_dir / "anim_death.png", columns=8, scale=4)
    print(f"Death: {path} ({meta['frame_count']} frames)")

    # Hit reaction
    hit_frames = generate_hit_reaction(char, AnimationConfig(frame_count=4))
    path, meta = export_animation(hit_frames, out_dir / "anim_hit.png", columns=4, scale=4)
    print(f"Hit: {path} ({meta['frame_count']} frames)")

    # Interpolation demo: smooth between walk frame 0 and frame 3
    if len(walk_frames) >= 4:
        interp = interpolate_frames(walk_frames[0], walk_frames[3], steps=3)
        all_interp = [walk_frames[0]] + interp + [walk_frames[3]]
        path, _ = export_animation(all_interp, out_dir / "anim_interpolated.png", columns=5, scale=4)
        print(f"Interpolation demo: {path}")

    print(f"\nAll animations saved to {out_dir}")
