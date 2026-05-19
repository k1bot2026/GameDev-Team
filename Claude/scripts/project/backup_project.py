#!/usr/bin/env python3
"""Create project snapshots/backups."""

import shutil
from pathlib import Path
from datetime import datetime

GAMES_DIR = Path("/Volumes/ProjectData/GameDev/Games")


def backup_project(game_name: str, label: str = None) -> Path:
    """Create a backup snapshot of a game project."""
    project_dir = GAMES_DIR / game_name
    backups_dir = project_dir / "backups"
    backups_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"{game_name}_{timestamp}"
    if label:
        backup_name += f"_{label}"

    backup_path = backups_dir / backup_name

    # Copy project excluding backups and exports directories
    def ignore_dirs(directory, contents):
        ignored = []
        if Path(directory) == project_dir:
            ignored = ["backups", "exports", ".godot"]
        return ignored

    shutil.copytree(project_dir, backup_path, ignore=ignore_dirs)

    # Calculate size
    total_size = sum(f.stat().st_size for f in backup_path.rglob("*") if f.is_file())
    size_mb = total_size / (1024 * 1024)

    print(f"Backup created: {backup_path.name} ({size_mb:.1f} MB)")
    return backup_path


def list_backups(game_name: str) -> list:
    """List all backups for a game."""
    backups_dir = GAMES_DIR / game_name / "backups"
    if not backups_dir.exists():
        return []

    backups = sorted(backups_dir.iterdir(), reverse=True)
    for b in backups:
        if b.is_dir():
            size = sum(f.stat().st_size for f in b.rglob("*") if f.is_file())
            print(f"  {b.name} ({size / (1024*1024):.1f} MB)")
    return backups


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Backup game project")
    parser.add_argument("action", choices=["create", "list"])
    parser.add_argument("--name", required=True, help="Game name")
    parser.add_argument("--label", help="Backup label")
    args = parser.parse_args()

    if args.action == "create":
        backup_project(args.name, args.label)
    else:
        list_backups(args.name)
