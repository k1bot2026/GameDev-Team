# Godot Engine Setup

## Installation
- **Engine:** Godot 4.x (installed via Homebrew)
- **Command:** `godot` (available in PATH via /opt/homebrew/bin/godot)
- **Version check:** `godot --version`

## Running Games
```bash
# Run a project
godot --path /Volumes/ProjectData/GameDev/Games/<GameName>

# Run in debug mode
godot --path /Volumes/ProjectData/GameDev/Games/<GameName> --debug

# Run specific scene
godot --path /Volumes/ProjectData/GameDev/Games/<GameName> res://scenes/main.tscn
```

## Exporting
```bash
# Export for macOS
godot --headless --path <project> --export-release "macOS" exports/game.dmg

# Export for Windows
godot --headless --path <project> --export-release "Windows Desktop" exports/game.exe

# Export for Linux
godot --headless --path <project> --export-release "Linux" exports/game.x86_64

# Export for Web
godot --headless --path <project> --export-release "Web" exports/index.html
```

## Pixel Art Project Settings
These settings are critical for pixel art games:
- `rendering/textures/canvas_textures/default_texture_filter = 0` (Nearest)
- `display/window/stretch/mode = "viewport"`
- `display/window/stretch/aspect = "keep"`
- Disable mipmaps on all textures
- Use integer scaling when possible

## Python Requirements
- Python 3.x
- Pillow (PIL) library for pixel art generation
- Install: `pip3 install Pillow`
