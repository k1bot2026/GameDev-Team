# Setup Verificatie

Controleer en installeer alle benodigdheden voor game development.

## Wat te doen

### 1. Godot Engine
```bash
godot --version
```
Als niet gevonden: `brew install --cask godot`

### 2. Python + Pillow
```bash
python3 --version
python3 -c "from PIL import Image; print('Pillow OK')"
```
Als Pillow mist: `pip3 install Pillow`

### 3. Mappenstructuur
Verifieer dat alle mappen in `GameDev/` bestaan:
- `Claude/agents/` (6 bestanden)
- `Claude/skills/` (7 bestanden)
- `Claude/scripts/art/` (10 bestanden)
- `Claude/scripts/project/` (4 bestanden)
- `Claude/scripts/godot/` (3 bestanden)
- `Claude/templates/` (2 templates + project-template/)
- `Claude/references/palettes/` (4 paletten)
- `Games/` (kan leeg zijn)
- `SharedAssets/`

### 4. Script Verificatie
Test de kern scripts:
```bash
python3 -c "import sys; sys.path.insert(0, '/Volumes/ProjectData/GameDev/Claude/scripts/art'); from pixel_artist import create_image; print('Art scripts OK')"
```

### 5. Rapporteer
Geef een overzicht van wat werkt en wat eventueel gefixt moet worden.
