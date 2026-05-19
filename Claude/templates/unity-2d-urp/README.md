# Unity 2D URP Starter Template

Starter files voor een nieuw Unity 2D (URP) game project met opinionated defaults:
- Unity 6 LTS (6000.0.x)
- URP 2D Renderer (2D lights, sprite shaders)
- New Input System (niet de legacy `Input.GetKey`)
- Cinemachine voor cameras
- TextMeshPro
- **MCP for Unity pre-geconfigureerd** — agents kunnen direct in de Editor werken
- Git-ready `.gitignore` + Force Text asset serialization

## Hoe dit template te gebruiken

### Optie A — Snelle start (kopie)
```bash
# Vervang <GameName> met je project naam
GAME=<GameName>
cp -r /Volumes/ProjectData/GameDev/Claude/templates/unity-2d-urp "/Volumes/ProjectData/GameDev/Games/$GAME"
cd "/Volumes/ProjectData/GameDev/Games/$GAME"
git init && git add -A && git commit -m "Initial commit from unity-2d-urp template"
```

Dan in Unity Hub → **Open** → navigeer naar de map → Unity detecteert `Packages/manifest.json` en regenereert `Library/` + `ProjectSettings/` automatisch op eerste open.

### Optie B — Nieuw Unity Hub project + merge
1. Unity Hub → **New project** → **2D (URP)** template → pad `/Volumes/ProjectData/GameDev/Games/<GameName>`
2. Sluit Unity
3. Kopieer `.gitignore` + `Packages/manifest.json` uit dit template over de gegenereerde versies heen
4. Kopieer `Assets/` folder structuur erin
5. Heropen het project in Unity → packages worden geïnstalleerd

## Wat zit erin

```
unity-2d-urp/
├── .gitignore                  # Unity-spec gitignore
├── README.md                   # dit bestand
├── Packages/
│   └── manifest.json           # package dependencies
└── Assets/
    ├── Scripts/
    │   ├── Runtime/.keep       # game code
    │   └── Editor/.keep        # editor tools (custom inspectors etc)
    ├── Scenes/.keep            # .unity scene files
    ├── Prefabs/.keep           # reusable GameObject templates
    ├── Art/
    │   ├── Sprites/.keep
    │   └── Palettes/.keep
    ├── Audio/
    │   ├── Music/.keep
    │   └── SFX/.keep
    ├── Settings/.keep          # URP asset, Input Actions asset
    └── ScriptableObjects/.keep # data assets (weapon configs etc)
```

## Na eerste open: aanbevolen instellingen

**Edit → Project Settings:**
- **Editor** → Asset Serialization = **Force Text**, Version Control = **Visible Meta Files**
- **Player** → Company Name + Product Name invullen
- **Input System Package** → Active Input Handling = **Input System Package (New)** (vereist een editor restart)

**Scenes → Build Settings:**
- Voeg minstens `MainMenu.unity` en `Game.unity` toe (maak ze aan in `Assets/Scenes/`)

## MCP for Unity activeren

Het `com.coplaydev.unity-mcp` package wordt automatisch geïnstalleerd via `manifest.json`. Na eerste open:
1. `Window → MCP for Unity` → Start Server
2. Verifieer dat de Hermes `unity` MCP server aan de andere kant verbindt
3. Laad de `unity-mcp-guide` skill in je agent sessie — je kunt nu scenes bewerken, GameObjects spawnen, scripts compileren via MCP

## Gerelateerde skills (Hermes)
- `unity-fundamentals`
- `csharp-unity-patterns`
- `unity-mcp-guide`
- `unity-editor-extensions`
