#!/usr/bin/env python3
"""Export/build a Godot game project."""

import subprocess
import sys
from pathlib import Path

GAMES_DIR = Path("/Volumes/ProjectData/GameDev/Games")


def build_game(game_name: str, platform: str = "macOS", output_name: str = None) -> Path:
    """Build/export a game for the specified platform."""
    project_dir = GAMES_DIR / game_name
    exports_dir = project_dir / "exports"
    exports_dir.mkdir(exist_ok=True)

    if output_name is None:
        output_name = game_name.lower().replace(" ", "_")

    platform_config = {
        "macos": {"preset": "macOS", "ext": ".dmg", "file": f"{output_name}.dmg"},
        "windows": {"preset": "Windows Desktop", "ext": ".exe", "file": f"{output_name}.exe"},
        "linux": {"preset": "Linux", "ext": ".x86_64", "file": f"{output_name}.x86_64"},
        "web": {"preset": "Web", "ext": ".html", "file": "index.html"},
    }

    config = platform_config.get(platform.lower())
    if not config:
        raise ValueError(f"Unknown platform: {platform}. Options: {list(platform_config.keys())}")

    output_path = exports_dir / config["file"]

    cmd = [
        "godot", "--headless",
        "--path", str(project_dir),
        "--export-release", config["preset"],
        str(output_path)
    ]

    print(f"Building '{game_name}' for {platform}...")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"Build failed:\n{result.stderr}")
        return None

    print(f"Build complete: {output_path}")
    return output_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Build/export a Godot game")
    parser.add_argument("--name", required=True, help="Game name")
    parser.add_argument("--platform", default="macOS", help="Target platform (macOS/Windows/Linux/Web)")
    parser.add_argument("--output", help="Output filename (without extension)")
    args = parser.parse_args()
    build_game(args.name, args.platform, args.output)
