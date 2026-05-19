#!/usr/bin/env python3
"""Start, stop, and restart Godot game instances."""

import subprocess
import signal
import os
import sys
import time
import json
from pathlib import Path

GAMES_DIR = Path("/Volumes/ProjectData/GameDev/Games")
PID_DIR = Path("/tmp/gamedev_pids")


def get_pid_file(game_name: str) -> Path:
    """Get the PID file path for a game."""
    PID_DIR.mkdir(exist_ok=True)
    return PID_DIR / f"{game_name}.pid"


def is_process_running(pid: int) -> bool:
    """Check if a process is still running."""
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def stop_game(game_name: str) -> bool:
    """Stop a running game instance."""
    pid_file = get_pid_file(game_name)
    if not pid_file.exists():
        return False

    try:
        pid = int(pid_file.read_text().strip())
        if is_process_running(pid):
            os.kill(pid, signal.SIGTERM)
            time.sleep(0.5)
            if is_process_running(pid):
                os.kill(pid, signal.SIGKILL)
            print(f"Stopped game '{game_name}' (PID: {pid})")
        pid_file.unlink()
        return True
    except (ValueError, ProcessLookupError, PermissionError) as e:
        print(f"Warning: Error stopping game: {e}")
        pid_file.unlink(missing_ok=True)
        return False


def start_game(game_name: str, scene: str = None, debug: bool = False) -> int:
    """Start a game instance. Returns PID."""
    project_dir = GAMES_DIR / game_name

    if not project_dir.exists():
        raise FileNotFoundError(f"Project '{game_name}' not found at {project_dir}")

    if not (project_dir / "project.godot").exists():
        raise FileNotFoundError(f"No project.godot found in {project_dir}")

    # Stop existing instance
    stop_game(game_name)

    # Build command
    cmd = ["godot", "--path", str(project_dir)]
    if debug:
        cmd.append("--debug")
    if scene:
        cmd.append(scene)

    # Start game
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        start_new_session=True
    )

    # Save PID
    pid_file = get_pid_file(game_name)
    pid_file.write_text(str(process.pid))

    print(f"Started '{game_name}' (PID: {process.pid})")
    if scene:
        print(f"   Scene: {scene}")

    return process.pid


def restart_game(game_name: str, scene: str = None, debug: bool = False) -> int:
    """Restart a game (stop + start)."""
    stop_game(game_name)
    time.sleep(0.3)
    return start_game(game_name, scene, debug)


def status(game_name: str = None) -> dict:
    """Get status of running games."""
    PID_DIR.mkdir(exist_ok=True)
    result = {}

    for pid_file in PID_DIR.glob("*.pid"):
        name = pid_file.stem
        if game_name and name != game_name:
            continue
        try:
            pid = int(pid_file.read_text().strip())
            running = is_process_running(pid)
            result[name] = {"pid": pid, "running": running}
            if not running:
                pid_file.unlink()
        except ValueError:
            pid_file.unlink()

    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Manage Godot game instances")
    parser.add_argument("action", choices=["start", "stop", "restart", "status"])
    parser.add_argument("--name", help="Game name")
    parser.add_argument("--scene", help="Specific scene to run")
    parser.add_argument("--debug", action="store_true", help="Run in debug mode")
    args = parser.parse_args()

    if args.action == "status":
        games = status(args.name)
        if not games:
            print("No running games.")
        for name, info in games.items():
            state = "Running" if info["running"] else "Stopped"
            print(f"  {name}: {state} (PID: {info['pid']})")
    elif args.action == "start":
        if not args.name:
            print("Error: --name required"); sys.exit(1)
        start_game(args.name, args.scene, args.debug)
    elif args.action == "stop":
        if not args.name:
            print("Error: --name required"); sys.exit(1)
        stop_game(args.name)
    elif args.action == "restart":
        if not args.name:
            print("Error: --name required"); sys.exit(1)
        restart_game(args.name, args.scene, args.debug)
