# Godot MCP Server — Referentie

## Overzicht
De Godot MCP server (`@coding-solo/godot-mcp`) geeft directe toegang tot de Godot Engine vanuit Claude Code. Dit maakt een echte feedback loop mogelijk: code schrijven → project runnen → output opvangen → itereren.

**MCP Server:** `godot` (stdio transport via `npx @coding-solo/godot-mcp`)
**Vereisten:** Node.js ≥18, Godot Engine in PATH

## Beschikbare Tools

### Editor & Uitvoering

| Tool | Beschrijving |
|------|-------------|
| Launch editor | Open Godot editor voor een project |
| Run project | Start project in debug modus |
| Stop project | Stop een draaiend project |
| Get version | Controleer Godot versie |

### Project Management

| Tool | Beschrijving |
|------|-------------|
| List projects | Scan directory voor Godot projecten |
| Get project structure | Haal project structuur op |
| Analyze project | Gedetailleerde project analyse |

### Scene Operaties

| Tool | Beschrijving |
|------|-------------|
| Create scene | Maak nieuwe scene met root node type |
| Add node | Voeg node toe met properties |
| Load sprite | Laad texture in Sprite2D node |
| Save scene | Sla scene op (met variant opties) |
| Export MeshLibrary | Exporteer 3D scenes als MeshLibrary |

### Debug & UID

| Tool | Beschrijving |
|------|-------------|
| Capture console | Vang console output en errors op |
| Get UID | Haal UID op voor bestanden (Godot 4.4+) |
| Update UID refs | Werk UID referenties bij |

## Workflow Patronen

### Live Development Loop (met MCP)
```
1. Developer schrijft/bewerkt GDScript (Write/Edit tools)
2. Godot MCP: run project → game start
3. Godot MCP: capture console → bekijk output/errors
4. Als error: fix code → herhaal
5. Als OK: Godot MCP stop project
6. Volgende iteratie
```

### Scene Bouwen via MCP
```
1. Godot MCP: create scene (root type "Node2D", naam "Level1")
2. Godot MCP: add node (type "CharacterBody2D", naam "Player", parent=".")
3. Godot MCP: add node (type "Sprite2D", parent="Player")
4. Godot MCP: load sprite (texture pad, naar Sprite2D node)
5. Godot MCP: add node (type "CollisionShape2D", parent="Player")
6. Godot MCP: save scene
```

### Debug Workflow
```
1. Godot MCP: run project
2. Godot MCP: capture console → bekijk errors
3. Analyseer errors
4. Fix in code
5. Godot MCP: stop project
6. Godot MCP: run project → test fix
```

## Vergelijking met Python Scripts

| Actie | Godot MCP | Python Scripts |
|-------|-----------|----------------|
| Project runnen | Direct via engine | `run_game.py` (process management) |
| Scene maken | Live in engine | `scene_builder.py` (genereer .tscn tekst) |
| Nodes toevoegen | Direct manipulatie | Handmatig .tscn bewerken |
| Debug output | Real-time capture | Stderr van process |
| Asset import | Automatisch via engine | `import_fixer.py` (genereer .import files) |

**Aanbeveling:** Gebruik Godot MCP als primaire tool voor scene manipulatie en project uitvoering. Val terug op Python scripts wanneer de MCP niet beschikbaar is of voor batch operaties.

## Configuratie
Geconfigureerd in `.claude.json` met:
- `GODOT_PATH=/opt/homebrew/bin/godot`
- Transport: stdio via `npx @coding-solo/godot-mcp`
