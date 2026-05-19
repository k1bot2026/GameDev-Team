# Unity Development — Skill Pointers

Unity is nu een first-class engine in dit workspace naast Godot.

## Canonieke skills (Hermes skills registry)
De volledige Unity kennisbasis staat in `~/.hermes/skills/gaming/`:

| Skill | Trigger |
|---|---|
| `unity-fundamentals` | Project structure, Hub, render pipelines, Scenes/Prefabs/GameObjects |
| `csharp-unity-patterns` | MonoBehaviour lifecycle, ScriptableObjects, Coroutines, Input System, pooling |
| `unity-editor-cli` | Headless `-batchmode` builds, CI, `-executeMethod` |
| `unity-mcp-guide` | Controlling Unity Editor via MCP for Unity (CoplayDev) — resources, tools, workflows |
| `unity-modding-bepinex` | BepInEx plugins, Harmony patches, Mono vs IL2CPP, Thunderstore publishing |
| `unity-editor-extensions` | Custom Inspectors, EditorWindows, PropertyDrawers, UPM packages |

## MCP integratie
- **MCP server:** `mcp-for-unity` (stdio), geregistreerd in `~/.hermes/config.yaml` als `unity`
- **Unity-side package:** `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main`
  → installeer per Unity project via Package Manager → `+` → Add package from git URL
- **Source repo (mirror):** `/Volumes/ProjectData/GameDev/UnityMCP/unity-mcp/`

## Unity Hub
Geïnstalleerd op `/Applications/Unity Hub.app`. Na het eerste gebruik van de Hub:
- Sign in met Unity ID
- Licenses → Add → Get a free personal license
- Installs → Install Editor → kies Unity 6 LTS (`6000.x`) met Mac Build Support (IL2CPP)

## Nieuwe Unity project checklist
1. Unity Hub → New project → 2D (URP) of 3D (URP) template
2. Sla op in `/Volumes/ProjectData/GameDev/Games/<GameNaam>/`
3. `git init` + copy Unity `.gitignore`
4. Package Manager → Add package from git URL → `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main`
5. Open `Window > MCP for Unity` om de bridge te starten
6. Laad de `unity-mcp-guide` skill en je kunt direct via MCP aan de slag
