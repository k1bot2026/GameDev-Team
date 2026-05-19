"""
effect_gen.py - Effect Sprite Sheet Generator

Generate animated visual effect sprite sheets:
- Explosion (expanding circular particles)
- Smoke / dust puff
- Spark / hit effect
- Magic / energy effect
- Trail effect
- Muzzle flash

Each generator produces a list of frames that can be exported as a sprite sheet.

Requirements: Pillow, pixel_artist.py
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Sequence

from PIL import Image

from pixel_artist import (
    Color,
    TRANSPARENT,
    create_image,
    darken,
    draw_circle,
    draw_filled_rect,
    lighten,
    lerp_color,
    put_pixel,
    get_pixel,
    rgba,
    rgb,
    save_png,
    save_sprite_sheet,
    scale_nearest,
    stamp,
)


# ===================================================================
# Particle system (shared by multiple effects)
# ===================================================================

@dataclass
class Particle:
    """A single particle in an effect."""
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    life: float = 1.0        # 1.0 = full life, 0.0 = dead
    decay: float = 0.1       # Life lost per frame
    color: Color = rgb(255, 200, 100)
    size: int = 1
    gravity: float = 0.0

    def update(self) -> None:
        """Advance the particle by one frame."""
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.life = max(0.0, self.life - self.decay)

    @property
    def alive(self) -> bool:
        return self.life > 0.0

    def draw(self, img: Image.Image) -> None:
        """Draw the particle onto an image."""
        if not self.alive:
            return
        alpha = int(255 * min(1.0, self.life))
        color = (*self.color[:3], alpha)
        ix, iy = int(round(self.x)), int(round(self.y))
        if self.size <= 1:
            put_pixel(img, ix, iy, color)
        else:
            for dy in range(self.size):
                for dx in range(self.size):
                    put_pixel(img, ix + dx, iy + dy, color)


@dataclass
class EffectConfig:
    """Shared configuration for effect generators."""
    frame_count: int = 8
    canvas_size: int = 32
    seed: Optional[int] = None


# ===================================================================
# Explosion effect
# ===================================================================

def generate_explosion(
    config: Optional[EffectConfig] = None,
    core_color: Color = rgb(255, 220, 100),
    mid_color: Color = rgb(255, 120, 30),
    outer_color: Color = rgb(180, 50, 20),
    smoke_color: Color = rgb(80, 70, 60),
    particle_count: int = 24,
) -> list[Image.Image]:
    """Generate an explosion effect sprite sheet.

    Phases:
    1. Flash/core expansion
    2. Fireball with particles flying outward
    3. Smoke dissipation and fade

    Returns:
        List of RGBA frame images.
    """
    cfg = config or EffectConfig()
    rng = random.Random(cfg.seed)
    cx = cy = cfg.canvas_size // 2
    frames: list[Image.Image] = []

    # Create particles
    particles: list[Particle] = []
    for _ in range(particle_count):
        angle = rng.uniform(0, 2 * math.pi)
        speed = rng.uniform(0.5, 2.5)
        # Choose color tier
        tier = rng.random()
        if tier < 0.3:
            color = core_color
        elif tier < 0.7:
            color = mid_color
        else:
            color = outer_color
        p = Particle(
            x=cx + rng.uniform(-1, 1),
            y=cy + rng.uniform(-1, 1),
            vx=math.cos(angle) * speed,
            vy=math.sin(angle) * speed,
            life=1.0,
            decay=1.0 / cfg.frame_count * rng.uniform(0.8, 1.5),
            color=color,
            size=rng.choice([1, 1, 1, 2]),
            gravity=rng.uniform(0.0, 0.1),
        )
        particles.append(p)

    # Smoke particles (slower, appear later)
    smoke_particles: list[Particle] = []
    for _ in range(particle_count // 3):
        angle = rng.uniform(0, 2 * math.pi)
        speed = rng.uniform(0.2, 0.8)
        smoke_particles.append(Particle(
            x=cx + rng.uniform(-2, 2),
            y=cy + rng.uniform(-2, 2),
            vx=math.cos(angle) * speed,
            vy=math.sin(angle) * speed - 0.3,  # Rise slightly
            life=1.0,
            decay=1.0 / cfg.frame_count * 0.6,
            color=smoke_color,
            size=rng.choice([1, 2, 2]),
        ))

    for frame_i in range(cfg.frame_count):
        t = frame_i / max(cfg.frame_count - 1, 1)
        img = create_image(cfg.canvas_size, cfg.canvas_size)

        # Core flash (first few frames)
        if t < 0.3:
            flash_radius = int(1 + t * 10)
            flash_alpha = int(255 * (1 - t / 0.3))
            flash_color = (*core_color[:3], flash_alpha)
            draw_circle(img, cx, cy, flash_radius, flash_color,
                        fill_color=flash_color)

        # Draw fire particles
        for p in particles:
            p.draw(img)
            p.update()

        # Draw smoke (starts after frame 2)
        if frame_i >= 2:
            for sp in smoke_particles:
                sp.draw(img)
                sp.update()

        frames.append(img)

    return frames


# ===================================================================
# Smoke / dust puff
# ===================================================================

def generate_smoke_puff(
    config: Optional[EffectConfig] = None,
    color: Color = rgb(180, 175, 170),
    particle_count: int = 12,
) -> list[Image.Image]:
    """Generate a smoke or dust puff effect.

    Particles expand outward and upward while fading.
    """
    cfg = config or EffectConfig(frame_count=6, canvas_size=24)
    rng = random.Random(cfg.seed)
    cx = cfg.canvas_size // 2
    cy = int(cfg.canvas_size * 0.6)  # Start lower
    frames: list[Image.Image] = []

    particles: list[Particle] = []
    for _ in range(particle_count):
        angle = rng.uniform(-math.pi, 0)  # Upward semicircle
        speed = rng.uniform(0.3, 1.2)
        shade = rng.uniform(-20, 20)
        p_color = rgba(
            max(0, min(255, color[0] + int(shade))),
            max(0, min(255, color[1] + int(shade))),
            max(0, min(255, color[2] + int(shade))),
            255,
        )
        particles.append(Particle(
            x=cx + rng.uniform(-2, 2),
            y=cy + rng.uniform(-1, 1),
            vx=math.cos(angle) * speed,
            vy=math.sin(angle) * speed - 0.2,
            life=1.0,
            decay=1.0 / cfg.frame_count * rng.uniform(0.7, 1.3),
            color=p_color,
            size=rng.choice([1, 2, 2, 3]),
        ))

    for frame_i in range(cfg.frame_count):
        img = create_image(cfg.canvas_size, cfg.canvas_size)
        for p in particles:
            p.draw(img)
            p.update()
            # Grow particles slightly over time
            if rng.random() < 0.2 and p.size < 3:
                p.size += 1
        frames.append(img)

    return frames


# ===================================================================
# Spark / hit effect
# ===================================================================

def generate_spark_hit(
    config: Optional[EffectConfig] = None,
    color: Color = rgb(255, 255, 200),
    accent_color: Color = rgb(255, 200, 50),
    spark_count: int = 8,
) -> list[Image.Image]:
    """Generate a spark/hit impact effect.

    A bright flash followed by sparks flying outward in lines.
    """
    cfg = config or EffectConfig(frame_count=5, canvas_size=24)
    rng = random.Random(cfg.seed)
    cx = cy = cfg.canvas_size // 2
    frames: list[Image.Image] = []

    # Pre-compute spark trajectories
    sparks: list[dict] = []
    for _ in range(spark_count):
        angle = rng.uniform(0, 2 * math.pi)
        length = rng.uniform(3, 8)
        sparks.append({
            "angle": angle,
            "length": length,
            "speed": rng.uniform(1.0, 2.0),
            "color": color if rng.random() < 0.6 else accent_color,
        })

    for frame_i in range(cfg.frame_count):
        t = frame_i / max(cfg.frame_count - 1, 1)
        img = create_image(cfg.canvas_size, cfg.canvas_size)

        # Central flash (first frame very bright, then fades)
        if t < 0.4:
            flash_alpha = int(255 * (1 - t / 0.4))
            flash_r = max(1, int(2 * (1 - t)))
            flash_c = (*color[:3], flash_alpha)
            draw_circle(img, cx, cy, flash_r, flash_c, fill_color=flash_c)

        # Spark lines
        for s in sparks:
            progress = min(1.0, t * s["speed"] * 1.5)
            fade = max(0.0, 1.0 - t * 1.2)
            alpha = int(255 * fade)
            if alpha <= 0:
                continue
            spark_color = (*s["color"][:3], alpha)

            # Line from center outward
            start_dist = s["length"] * max(0, progress - 0.3)
            end_dist = s["length"] * progress
            sx = int(cx + math.cos(s["angle"]) * start_dist)
            sy = int(cy + math.sin(s["angle"]) * start_dist)
            ex = int(cx + math.cos(s["angle"]) * end_dist)
            ey = int(cy + math.sin(s["angle"]) * end_dist)

            # Draw spark as line of pixels
            steps = max(abs(ex - sx), abs(ey - sy), 1)
            for step in range(steps + 1):
                st = step / steps
                px = int(sx + (ex - sx) * st)
                py = int(sy + (ey - sy) * st)
                put_pixel(img, px, py, spark_color)

        frames.append(img)

    return frames


# ===================================================================
# Magic / energy effect
# ===================================================================

def generate_magic_effect(
    config: Optional[EffectConfig] = None,
    color_a: Color = rgb(100, 150, 255),
    color_b: Color = rgb(200, 100, 255),
    particle_count: int = 16,
) -> list[Image.Image]:
    """Generate a magic/energy swirl effect.

    Particles orbit and spiral outward with color shifting.
    """
    cfg = config or EffectConfig(frame_count=8, canvas_size=32)
    rng = random.Random(cfg.seed)
    cx = cy = cfg.canvas_size // 2
    frames: list[Image.Image] = []

    # Pre-compute orbital particles
    orbitals: list[dict] = []
    for _ in range(particle_count):
        orbitals.append({
            "angle": rng.uniform(0, 2 * math.pi),
            "radius": rng.uniform(2, 8),
            "speed": rng.uniform(0.3, 0.8),
            "expand": rng.uniform(0.1, 0.5),
            "phase": rng.uniform(0, 1),
            "size": rng.choice([1, 1, 2]),
        })

    for frame_i in range(cfg.frame_count):
        t = frame_i / max(cfg.frame_count - 1, 1)
        img = create_image(cfg.canvas_size, cfg.canvas_size)

        # Central glow
        glow_alpha = int(180 * (1.0 - t * 0.5))
        glow_radius = max(1, int(2 + t * 2))
        glow_color = lerp_color(color_a, color_b, t)
        glow_color = (*glow_color[:3], glow_alpha)
        draw_circle(img, cx, cy, glow_radius, glow_color, fill_color=glow_color)

        # Orbital particles
        for orb in orbitals:
            angle = orb["angle"] + t * orb["speed"] * 2 * math.pi
            radius = orb["radius"] + t * orb["expand"] * cfg.canvas_size * 0.3
            life = 1.0 - t * (0.5 + orb["phase"] * 0.5)
            if life <= 0:
                continue

            px = int(cx + math.cos(angle) * radius)
            py = int(cy + math.sin(angle) * radius)
            alpha = int(255 * max(0, life))
            c = lerp_color(color_a, color_b, (math.sin(angle + t * math.pi) + 1) / 2)
            p_color = (*c[:3], alpha)

            if orb["size"] <= 1:
                put_pixel(img, px, py, p_color)
            else:
                for dy in range(orb["size"]):
                    for dx in range(orb["size"]):
                        put_pixel(img, px + dx, py + dy, p_color)

        frames.append(img)

    return frames


# ===================================================================
# Trail effect
# ===================================================================

def generate_trail_effect(
    config: Optional[EffectConfig] = None,
    color: Color = rgb(100, 200, 255),
    trail_length: int = 6,
    direction: str = "right",
) -> list[Image.Image]:
    """Generate a motion trail effect (e.g., for projectiles or dashes).

    The trail fades in opacity and narrows over its length.

    Args:
        direction: 'right', 'left', 'up', or 'down'.
    """
    cfg = config or EffectConfig(frame_count=6, canvas_size=24)
    rng = random.Random(cfg.seed)
    cx = cy = cfg.canvas_size // 2
    frames: list[Image.Image] = []

    dir_map = {
        "right": (1, 0),
        "left": (-1, 0),
        "up": (0, -1),
        "down": (0, 1),
    }
    dx, dy = dir_map.get(direction, (1, 0))

    for frame_i in range(cfg.frame_count):
        t = frame_i / max(cfg.frame_count - 1, 1)
        img = create_image(cfg.canvas_size, cfg.canvas_size)

        # Trail segments (from tip to tail)
        for seg in range(trail_length):
            seg_t = seg / trail_length
            # Position: the tip moves forward, tail stays behind
            offset = int((trail_length - seg) * (1 + t * 2))
            seg_x = cx - dx * offset
            seg_y = cy - dy * offset

            # Fade and narrow
            alpha = int(255 * (1 - seg_t) * max(0, 1 - t * 0.5))
            if alpha <= 0:
                continue
            width = max(1, int(3 * (1 - seg_t)))
            seg_color = (*color[:3], alpha)

            # Draw a small cross/blob for each segment
            for w in range(-width // 2, width // 2 + 1):
                if dx != 0:
                    put_pixel(img, seg_x, seg_y + w, seg_color)
                else:
                    put_pixel(img, seg_x + w, seg_y, seg_color)

        # Bright tip
        tip_alpha = int(255 * max(0, 1 - t))
        tip_color = (*lighten(color, 0.3)[:3], tip_alpha)
        tip_x = cx + int(dx * t * trail_length)
        tip_y = cy + int(dy * t * trail_length)
        put_pixel(img, tip_x, tip_y, tip_color)
        # Small glow around tip
        for ddx in [-1, 1]:
            for ddy in [-1, 1]:
                glow_alpha = tip_alpha // 2
                if glow_alpha > 0:
                    put_pixel(img, tip_x + ddx, tip_y + ddy,
                              (*color[:3], glow_alpha))

        frames.append(img)

    return frames


# ===================================================================
# Muzzle flash
# ===================================================================

def generate_muzzle_flash(
    config: Optional[EffectConfig] = None,
    color: Color = rgb(255, 240, 150),
    bright_color: Color = rgb(255, 255, 230),
    smoke_color: Color = rgb(150, 145, 140),
    direction: str = "right",
) -> list[Image.Image]:
    """Generate a muzzle flash effect.

    Very fast: bright flash on frame 1, expanding cone on 2-3, smoke on 4+.
    """
    cfg = config or EffectConfig(frame_count=4, canvas_size=16)
    rng = random.Random(cfg.seed)
    frames: list[Image.Image] = []

    # Direction determines where the flash points
    dir_map = {"right": (1, 0), "left": (-1, 0), "up": (0, -1), "down": (0, 1)}
    dx, dy = dir_map.get(direction, (1, 0))

    # Origin at the edge of the canvas in the firing direction
    if dx > 0:
        ox, oy = 2, cfg.canvas_size // 2
    elif dx < 0:
        ox, oy = cfg.canvas_size - 3, cfg.canvas_size // 2
    elif dy < 0:
        ox, oy = cfg.canvas_size // 2, cfg.canvas_size - 3
    else:
        ox, oy = cfg.canvas_size // 2, 2

    for frame_i in range(cfg.frame_count):
        t = frame_i / max(cfg.frame_count - 1, 1)
        img = create_image(cfg.canvas_size, cfg.canvas_size)

        if frame_i == 0:
            # Bright initial flash
            flash_len = 5
            for step in range(flash_len):
                st = step / flash_len
                alpha = int(255 * (1 - st * 0.5))
                c = lerp_color(bright_color, color, st)
                px = ox + dx * step
                py = oy + dy * step
                put_pixel(img, px, py, (*c[:3], alpha))
                # Widen the flash slightly
                if step < 3:
                    if dx != 0:
                        put_pixel(img, px, py - 1, (*c[:3], alpha // 2))
                        put_pixel(img, px, py + 1, (*c[:3], alpha // 2))
                    else:
                        put_pixel(img, px - 1, py, (*c[:3], alpha // 2))
                        put_pixel(img, px + 1, py, (*c[:3], alpha // 2))
        elif frame_i == 1:
            # Expanding cone
            cone_len = 7
            for step in range(cone_len):
                st = step / cone_len
                alpha = int(200 * (1 - st))
                c = lerp_color(color, darken(color, 0.3), st)
                spread = max(0, step // 2)
                px = ox + dx * step
                py = oy + dy * step
                put_pixel(img, px, py, (*c[:3], alpha))
                for s in range(1, spread + 1):
                    if dx != 0:
                        put_pixel(img, px, py - s, (*c[:3], alpha // (s + 1)))
                        put_pixel(img, px, py + s, (*c[:3], alpha // (s + 1)))
                    else:
                        put_pixel(img, px - s, py, (*c[:3], alpha // (s + 1)))
                        put_pixel(img, px + s, py, (*c[:3], alpha // (s + 1)))
        else:
            # Smoke wisps
            for _ in range(4):
                sx = ox + dx * rng.randint(2, 5) + rng.randint(-1, 1)
                sy = oy + dy * rng.randint(2, 5) + rng.randint(-1, 1)
                smoke_alpha = int(120 * max(0, 1 - (t - 0.3) * 2))
                if smoke_alpha > 0:
                    put_pixel(img, sx, sy, (*smoke_color[:3], smoke_alpha))
                    put_pixel(img, sx + rng.choice([-1, 1]),
                              sy + rng.choice([-1, 0]),
                              (*smoke_color[:3], smoke_alpha // 2))

        frames.append(img)

    return frames


# ===================================================================
# Export helpers
# ===================================================================

def export_effect(
    frames: list[Image.Image],
    path: Path,
    columns: int = 0,
    scale: int = 1,
) -> tuple[Path, dict]:
    """Export effect frames as a sprite sheet."""
    if scale > 1:
        frames = [scale_nearest(f, scale) for f in frames]
    return save_sprite_sheet(frames, path, columns=columns if columns > 0 else len(frames))


# ===================================================================
# Demo
# ===================================================================

if __name__ == "__main__":
    print("effect_gen.py - Effect Sprite Sheet Generator")
    print("=" * 50)

    out_dir = Path(__file__).parent / "output"

    # Explosion
    explosion_frames = generate_explosion(
        EffectConfig(frame_count=8, canvas_size=32, seed=42)
    )
    path, meta = export_effect(explosion_frames, out_dir / "fx_explosion.png", scale=4)
    print(f"Explosion: {path} ({meta['frame_count']} frames)")

    # Smoke puff
    smoke_frames = generate_smoke_puff(
        EffectConfig(frame_count=6, canvas_size=24, seed=42)
    )
    path, meta = export_effect(smoke_frames, out_dir / "fx_smoke.png", scale=4)
    print(f"Smoke: {path} ({meta['frame_count']} frames)")

    # Spark hit
    spark_frames = generate_spark_hit(
        EffectConfig(frame_count=5, canvas_size=24, seed=42)
    )
    path, meta = export_effect(spark_frames, out_dir / "fx_spark.png", scale=4)
    print(f"Spark: {path} ({meta['frame_count']} frames)")

    # Magic
    magic_frames = generate_magic_effect(
        EffectConfig(frame_count=8, canvas_size=32, seed=42)
    )
    path, meta = export_effect(magic_frames, out_dir / "fx_magic.png", scale=4)
    print(f"Magic: {path} ({meta['frame_count']} frames)")

    # Trail
    trail_frames = generate_trail_effect(
        EffectConfig(frame_count=6, canvas_size=24, seed=42),
        direction="right",
    )
    path, meta = export_effect(trail_frames, out_dir / "fx_trail.png", scale=4)
    print(f"Trail: {path} ({meta['frame_count']} frames)")

    # Muzzle flash
    muzzle_frames = generate_muzzle_flash(
        EffectConfig(frame_count=4, canvas_size=16, seed=42),
        direction="right",
    )
    path, meta = export_effect(muzzle_frames, out_dir / "fx_muzzle.png", scale=4)
    print(f"Muzzle flash: {path} ({meta['frame_count']} frames)")

    print(f"\nAll effects saved to {out_dir}")
