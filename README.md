# GameDev-Team

![Godot](https://img.shields.io/badge/Godot-4.x-478CBF?logo=godotengine&logoColor=white)
![GDScript](https://img.shields.io/badge/GDScript-Language-478CBF)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude_Code-Agents-D97757?logo=anthropic&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

AI-powered indie game development team -- 8 specialized Claude Code agents for Godot 4 and Unity game development.

---

## Agent Workflow

```mermaid
flowchart TD
    GD[Game Director] -->|orchestrates| DEV[Developer]
    GD -->|orchestrates| UDEV[Developer - Unity]
    GD -->|orchestrates| ART[Artist]
    GD -->|orchestrates| DES[Game Designer]
    GD -->|orchestrates| QA[QA Tester]
    GD -->|orchestrates| AUD[Audio Designer]
    GD -->|orchestrates| DOC[Documentation Rules]

    DEV -->|GDScript, scenes, systems| D1[Game Code]
    UDEV -->|C#, Unity scenes| D2[Unity Code]
    ART -->|pixel art, sprites, tilesets| D3[Art Assets]
    DES -->|mechanics, levels, balancing| D4[Design Documents]
    QA -->|tests, bug reports| D5[Quality Reports]
    AUD -->|SFX, music, ambience| D6[Audio Assets]
```

---

## Agent Roster

| Agent | File | Role | Responsibilities |
|-------|------|------|------------------|
| Game Director | `Claude/agents/game-director.md` | Lead Orchestrator | Coordinates all agents, manages priorities, reviews work, runs keep-working loop |
| Developer | `Claude/agents/developer.md` | Godot Developer | GDScript, scene building, game systems via Godot MCP |
| Developer (Unity) | `Claude/agents/developer-unity.md` | Unity Developer | C# scripting, Unity scenes, Unity MCP integration |
| Artist | `Claude/agents/artist.md` | Pixel Art Agent | Pixel art via PixelLab MCP and Python/Pillow scripts |
| Game Designer | `Claude/agents/game-designer.md` | Design Lead | Game mechanics, level design, balancing, GDD maintenance |
| QA Tester | `Claude/agents/qa-tester.md` | Quality Assurance | Testing, bug tracking, regression checks |
| Audio Designer | `Claude/agents/audio-designer.md` | Audio Lead | Sound effects, music, ambience design |
| Documentation | `Claude/agents/documentation-rules.md` | Doc Standards | Enforces mandatory documentation rules for all agents |

---

## Commands

21 custom `/gamedev:*` commands organized by category:

### Project Management

| Command | Description |
|---------|-------------|
| `/gamedev:new-game` | Create a new game project (Godot or Unity) |
| `/gamedev:list` | List all game projects |
| `/gamedev:status` | Show current project status |
| `/gamedev:save` | Save/commit project state |
| `/gamedev:setup` | Configure engine and tooling |
| `/gamedev:help` | Show all available commands |

### Development

| Command | Description |
|---------|-------------|
| `/gamedev:run` | Run the game via Godot MCP or Python |
| `/gamedev:stop` | Stop the running game |
| `/gamedev:build` | Build/export the game |
| `/gamedev:scene` | Scene operations (create, modify, inspect) |
| `/gamedev:test` | Run tests |

### Art Pipeline

| Command | Description |
|---------|-------------|
| `/gamedev:art` | Generate pixel art assets |
| `/gamedev:art:review` | Review art assets |
| `/gamedev:art:revise` | Revise art based on feedback |
| `/gamedev:art:approve` | Approve art asset as final |
| `/gamedev:art:palette` | Manage color palettes |
| `/gamedev:assets` | Asset management and catalog |

### Design

| Command | Description |
|---------|-------------|
| `/gamedev:design` | Game design operations |
| `/gamedev:style` | Art style guide operations |

### Autonomous Mode

| Command | Description |
|---------|-------------|
| `/gamedev:keep-working` | Start autonomous development loop |
| `/gamedev:keep-working:stop` | Stop the autonomous loop |

---

## Scripts

### Art Scripts (`Claude/scripts/art/`)

| Script | Purpose |
|--------|---------|
| `pixel_artist.py` | Core pixel art generation |
| `sprite_builder.py` | Sprite construction and assembly |
| `tileset_builder.py` | Tileset generation |
| `animation_gen.py` | Sprite animation generation |
| `sheet_compiler.py` | Spritesheet compilation |
| `effect_gen.py` | Visual effect generation |
| `ui_builder.py` | UI element creation |
| `preview_gen.py` | Asset preview generation |
| `palette_manager.py` | Color palette management |
| `palette_validator.py` | Palette compliance validation |
| `asset_importer.py` | Asset import pipeline |
| `extract_sprites.py` | Sprite extraction from sheets |

### Godot Scripts (`Claude/scripts/godot/`)

| Script | Purpose |
|--------|---------|
| `import_fixer.py` | Fix Godot import settings (nearest-neighbor, no mipmaps) |
| `resource_gen.py` | Generate Godot resources |
| `scene_builder.py` | Programmatic scene construction |

### Project Scripts (`Claude/scripts/project/`)

| Script | Purpose |
|--------|---------|
| `create_project.py` | Create new game project from template |
| `run_game.py` | Launch game for testing |
| `build_game.py` | Build/export game binary |
| `backup_project.py` | Project backup utility |

---

## Knowledge Base and Skills

Located in `Claude/skills/`:

| Skill File | Topic |
|------------|-------|
| `godot-fundamentals.md` | Godot Engine core concepts |
| `gdscript-patterns.md` | GDScript coding patterns and best practices |
| `godot-mcp-guide.md` | Godot MCP integration reference |
| `unity.md` | Unity development fundamentals |
| `pixel-art-guide.md` | Pixel art techniques and rules |
| `pixellab-guide.md` | PixelLab MCP usage guide |
| `game-design-principles.md` | Game design theory and patterns |
| `level-design.md` | Level design methodology |
| `audio-design.md` | Game audio design principles |
| `ui-design-games.md` | Game UI/UX design guide |

## Templates

Located in `Claude/templates/`:

| Template | Purpose |
|----------|---------|
| `gdd-template.md` | Game Design Document template |
| `game-scenarios-template.md` | Gameplay loops, encounters, exploration, items |
| `map-design-template.md` | World structure, areas, rooms, tiles, objects, NPCs |
| `ui-design-template.md` | HUD, menus, inventory, dialogue system, feedback |
| `asset-registry-template.md` | Comprehensive asset catalog with ID system |
| `items-database-template.md` | Items, equipment, loot tables, shops, balancing |
| `style-guide-template.md` | Art style guide template |
| `keep-working-universal-prompt.md` | Universal keep-working loop prompt |
| `project-template/` | Starter project directory structure |
| `scene-templates/` | Reusable scene templates |
| `unity-2d-urp/` | Unity 2D URP project template |

## References

Located in `Claude/references/`:

- **Palettes:** `dawnbringer32.json`, `endesga32.json`, `endesga64.json`, `pico8.json`
- **Palette Exceptions:** `palette-exceptions.json`
- **Sprite Examples:** `sprite-examples/`
- **Cheat Sheets:** `cheat-sheets/`

---

## Engine Support

| Engine | Version | Language | Use Case |
|--------|---------|----------|----------|
| Godot | 4.x | GDScript | 2D pixel art, rapid prototyping, open source projects |
| Unity | 6 LTS | C# | 3D games, mobile/console publishing, modding (BepInEx) |

**Default:** Godot for new 2D indie projects. Unity when 3D, Asset Store packages, or C# are needed.

---

## MCP Integrations

| MCP Server | Purpose |
|------------|---------|
| **Godot MCP** (`@coding-solo/godot-mcp`) | Direct engine control -- run/stop game, scene operations, debug capture, project analysis |
| **PixelLab MCP** | AI pixel art generation -- characters, tilesets, map objects, animations |
| **Unity MCP** (`mcp-for-unity`) | Unity Editor control via stdio server |

---

## Keep-Working Loop

The autonomous development loop runs continuously when activated via `/gamedev:keep-working`:

```mermaid
stateDiagram-v2
    [*] --> ASSESS
    ASSESS --> PLAN : evaluate project state
    PLAN --> ASSIGN : create prioritized tasks
    ASSIGN --> EXECUTE : delegate to agents
    EXECUTE --> REVIEW : agents complete work
    REVIEW --> TEST : lead reviews output
    TEST --> DOCUMENT : run game and validate
    DOCUMENT --> REPORT : update all docs
    REPORT --> ASSESS : report progress, loop
```

**Focus options:** `focus:art`, `focus:gameplay`, `focus:levels`, `focus:ui`, `focus:story`, `focus:polish`

The Game Director continuously orchestrates the team: reads project docs, identifies gaps, writes new tasks to `docs/backlog.md`, assigns work, reviews results, tests the game, and documents everything. The loop never concludes on its own -- a game is never "done."

---

## Installation and Setup

### Prerequisites

- **macOS** (Darwin)
- **Python 3.x** with Pillow (`pip install Pillow`)
- **Godot 4.x** installed via Homebrew (`brew install godot`)
- **Unity Hub** (optional, for Unity projects): `/Applications/Unity Hub.app`
- **Claude Code** with Agent Teams enabled (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`)

### Setup

1. Clone this repository into your GameDev workspace:

   ```bash
   git clone <repo-url> /path/to/GameDev/GameDev-Team
   ```

2. Copy `WORKSPACE-CONFIG.md` to your project root as `CLAUDE.md`:

   ```bash
   cp WORKSPACE-CONFIG.md ../CLAUDE.md
   ```

3. Configure MCP servers in your Claude Code settings:
   - **Godot MCP:** `claude mcp add godot -- npx @coding-solo/godot-mcp`
   - **PixelLab MCP:** `claude mcp add pixellab -- <pixellab-server-command>` (requires API key)
   - **Unity MCP:** Register `mcp-for-unity` stdio server (see `Claude/config/`)

4. Place commands in `.claude/commands/`:

   ```bash
   mkdir -p ../.claude/commands
   cp commands/* ../.claude/commands/
   ```

5. Start Claude Code and run `/gamedev:help` to verify the setup.

### Quick Start

```bash
# Create a new game
/gamedev:new-game

# Start autonomous development
/gamedev:keep-working

# Check project status
/gamedev:status
```

---

## License

MIT License

Copyright (c) 2026 k1bot2026

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES, OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
