#!/usr/bin/env python3
"""Generate Godot .tres resource files."""

from pathlib import Path
from typing import Any


def create_sprite_frames(name: str, animations: dict, output_path: Path):
    """Create a SpriteFrames .tres resource.

    Args:
        name: Resource name
        animations: Dict of {anim_name: {frames: [paths], speed: float, loop: bool}}
        output_path: Where to save the .tres file
    """
    lines = ['[gd_resource type="SpriteFrames" format=3]', '']

    # Add external resources for textures
    ext_resources = []
    ext_id = 0
    texture_map = {}

    for anim_name, anim_data in animations.items():
        for frame_path in anim_data.get("frames", []):
            if frame_path not in texture_map:
                ext_id += 1
                texture_map[frame_path] = str(ext_id)
                ext_resources.append(f'[ext_resource type="Texture2D" path="{frame_path}" id="{ext_id}"]')

    # Rebuild with correct load_steps
    lines = [f'[gd_resource type="SpriteFrames" load_steps={len(ext_resources) + 1} format=3]', '']
    lines.extend(ext_resources)
    lines.append('')

    # Build animations array
    lines.append('[resource]')
    anim_entries = []

    for anim_name, anim_data in animations.items():
        frames_list = []
        for frame_path in anim_data.get("frames", []):
            eid = texture_map[frame_path]
            frames_list.append(f'{{"duration": 1.0, "texture": ExtResource("{eid}")}}')

        speed = anim_data.get("speed", 8.0)
        loop = "true" if anim_data.get("loop", True) else "false"

        entry = (
            f'{{"frames": [{", ".join(frames_list)}], '
            f'"loop": {loop}, '
            f'"name": &"{anim_name}", '
            f'"speed": {speed}}}'
        )
        anim_entries.append(entry)

    lines.append(f'animations = [{", ".join(anim_entries)}]')

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text('\n'.join(lines))
    print(f"SpriteFrames resource saved: {output_path}")


def create_tileset_resource(tile_size: int, texture_path: str, output_path: Path):
    """Create a basic TileSet .tres resource."""
    content = f"""[gd_resource type="TileSet" load_steps=2 format=3]

[ext_resource type="Texture2D" path="{texture_path}" id="1"]

[resource]
tile_size = Vector2i({tile_size}, {tile_size})
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content)
    print(f"TileSet resource saved: {output_path}")


if __name__ == "__main__":
    # Example usage
    animations = {
        "idle": {
            "frames": ["res://assets/sprites/player/idle_0.png", "res://assets/sprites/player/idle_1.png"],
            "speed": 4.0,
            "loop": True
        },
        "walk": {
            "frames": ["res://assets/sprites/player/walk_0.png", "res://assets/sprites/player/walk_1.png"],
            "speed": 8.0,
            "loop": True
        }
    }
    print("Example SpriteFrames resource:")
    create_sprite_frames("player", animations, Path("/tmp/test_sprite_frames.tres"))
