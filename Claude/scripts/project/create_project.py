#!/usr/bin/env python3
"""Create a new Godot game project from the template."""

import argparse
import shutil
import json
from pathlib import Path
from datetime import datetime

TEMPLATE_DIR = Path("/Volumes/ProjectData/GameDev/Claude/templates/project-template")
GAMES_DIR = Path("/Volumes/ProjectData/GameDev/Games")
TEMPLATES_DIR = Path("/Volumes/ProjectData/GameDev/Claude/templates")


def create_project(name: str, viewport_width: int = 320, viewport_height: int = 180,
                   tile_size: int = 32, window_scale: int = 4) -> Path:
    """Create a new game project from template."""
    project_dir = GAMES_DIR / name

    if project_dir.exists():
        raise FileExistsError(f"Project '{name}' already exists at {project_dir}")

    # Copy template
    shutil.copytree(TEMPLATE_DIR, project_dir)

    # Remove .gitkeep files
    for gitkeep in project_dir.rglob(".gitkeep"):
        gitkeep.unlink()

    # Update project.godot
    project_godot = project_dir / "project.godot"
    content = project_godot.read_text()
    content = content.replace('config/name="GameName"', f'config/name="{name}"')
    content = content.replace('window/size/viewport_width=320', f'window/size/viewport_width={viewport_width}')
    content = content.replace('window/size/viewport_height=180', f'window/size/viewport_height={viewport_height}')
    content = content.replace('window/size/window_width_override=1280', f'window/size/window_width_override={viewport_width * window_scale}')
    content = content.replace('window/size/window_height_override=720', f'window/size/window_height_override={viewport_height * window_scale}')
    project_godot.write_text(content)

    # Create docs from templates
    docs_dir = project_dir / "docs"
    docs_dir.mkdir(exist_ok=True)

    # Copy GDD template
    gdd_template = TEMPLATES_DIR / "gdd-template.md"
    if gdd_template.exists():
        gdd_content = gdd_template.read_text().replace("[Game Name]", name)
        (docs_dir / "gdd.md").write_text(gdd_content)

    # Copy style guide template
    style_template = TEMPLATES_DIR / "style-guide-template.md"
    if style_template.exists():
        style_content = style_template.read_text().replace("[Game Name]", name)
        (docs_dir / "art-style-guide.md").write_text(style_content)

    # Create session log
    (docs_dir / "session-log.md").write_text(
        f"# Session Log: {name}\n\n"
        f"## Session 1 — {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        f"### Project Created\n"
        f"- Viewport: {viewport_width}x{viewport_height}\n"
        f"- Tile size: {tile_size}px\n"
        f"- Window scale: {window_scale}x\n\n"
        f"---\n"
    )

    # Create asset catalog
    (docs_dir / "asset-catalog.md").write_text(
        f"# Asset Catalog: {name}\n\n"
        f"| Asset | Type | Size | Frames | Status | Version | File |\n"
        f"|-------|------|------|--------|--------|---------|------|\n"
        f"| | | | | | | |\n\n"
        f"## Statuses\n"
        f"- **Todo** — Not started\n"
        f"- **Concept** — First version, awaiting review\n"
        f"- **Review** — In revision loop\n"
        f"- **Final** — Approved and integrated\n"
    )

    # Create todo
    (docs_dir / "todo.md").write_text(
        f"# Todo & Bugs: {name}\n\n"
        f"## Tasks\n"
        f"- [ ] Set up art style guide\n"
        f"- [ ] Create player character sprite\n"
        f"- [ ] Implement core mechanic\n\n"
        f"## Bugs\n"
        f"*No bugs reported yet*\n"
    )

    # Copy enhanced templates (game-scenarios, map-design, ui-design, asset-registry, items-database)
    enhanced_templates = {
        "game-scenarios-template.md": "game-scenarios.md",
        "map-design-template.md": "map-design.md",
        "ui-design-template.md": "ui-design.md",
        "asset-registry-template.md": "asset-registry.md",
        "items-database-template.md": "items-database.md",
    }
    for template_name, doc_name in enhanced_templates.items():
        template_path = TEMPLATES_DIR / template_name
        if template_path.exists():
            content = template_path.read_text().replace("[GameNaam]", name).replace("[Game Name]", name)
            (docs_dir / doc_name).write_text(content)

    # Create palette placeholder
    palette_json = project_dir / "assets" / "palette.json"
    palette_json.parent.mkdir(parents=True, exist_ok=True)
    palette_json.write_text(json.dumps({
        "name": f"{name} Palette",
        "based_on": "Not set — choose a base palette",
        "colors": []
    }, indent=2))

    print(f"Project '{name}' created at {project_dir}")
    print(f"   Viewport: {viewport_width}x{viewport_height}")
    print(f"   Window: {viewport_width * window_scale}x{viewport_height * window_scale}")
    print(f"   Tile size: {tile_size}px")
    return project_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a new Godot game project")
    parser.add_argument("--name", required=True, help="Game name")
    parser.add_argument("--viewport-width", type=int, default=320, help="Viewport width (default: 320)")
    parser.add_argument("--viewport-height", type=int, default=180, help="Viewport height (default: 180)")
    parser.add_argument("--tile-size", type=int, default=32, help="Tile size in pixels (default: 32)")
    parser.add_argument("--window-scale", type=int, default=4, help="Window scale multiplier (default: 4)")
    args = parser.parse_args()
    create_project(args.name, args.viewport_width, args.viewport_height, args.tile_size, args.window_scale)
