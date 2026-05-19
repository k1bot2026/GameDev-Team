# GameDev Workspace — Claude Code Configuration

## Project Overview
Indie game development workspace. **Twee ondersteunde engines**:
- **Godot Engine 4.x** — primair voor 2D / pixel art, snelle iteratie, open source
- **Unity 6 LTS** — voor 3D, mobile/console publishing, Asset Store, en modding van bestaande Unity games

Claude Code werkt als een volledig game development team met **echte agent teams** (parallelle processen).

## Taal
De gebruiker communiceert in het **Nederlands**. Antwoord in het Nederlands, behalve code/technische termen.
Skills en code comments zijn in het **Engels**.

## Engine Selectie — wanneer welke?
| Gebruik Godot voor | Gebruik Unity voor |
|---|---|
| 2D pixel art games | 3D games |
| Kleine/snelle prototypes | Mobile/console release |
| Open source projecten | Projecten die Asset Store pakketten nodig hebben |
| Lichtgewicht builds | Modding van bestaande Unity games (BepInEx) |
| GDScript voorkeur | C# / typed language voorkeur |

Bij twijfel → vraag de gebruiker. Default voor nieuwe 2D indie projecten = Godot.

## Directory Structuur
```
GameDev/
├── Claude/          # Claude's werkruimte (agents, skills, scripts, templates, references)
├── Games/           # Alle game projecten (Godot of Unity, gemengd)
├── UnityMCP/        # CoplayDev/unity-mcp repo (MCP bridge source)
└── SharedAssets/    # Gedeelde assets tussen projecten
```

## Key Paths
- Godot: `godot` (Homebrew, in PATH)
- Unity Hub: `/Applications/Unity Hub.app` (installeer Editors via Hub UI)
- Unity Editor (na install): `/Applications/Unity/Hub/Editor/<version>/Unity.app/Contents/MacOS/Unity`
- Unity MCP stdio server: `/Users/k1bot/.local/bin/mcp-for-unity` (geregistreerd als `unity` in Hermes config)
- Pixel art scripts: `Claude/scripts/art/`
- Project scripts: `Claude/scripts/project/`
- Godot helpers: `Claude/scripts/godot/`
- Agent definities: `Claude/agents/` (rolbeschrijvingen voor teammates)
- Skills/kennis: `Claude/skills/` (project-local), en `~/.hermes/skills/gaming/` (canonieke Hermes skills)
- Templates: `Claude/templates/`
- Paletten: `Claude/references/palettes/`

## Hermes Skills voor GameDev
Canonieke skills staan in `~/.hermes/skills/gaming/`:
- **Godot:** (bestaande project-local skills in `Claude/skills/godot-*.md`, `gdscript-patterns.md`)
- **Unity:** `unity-fundamentals`, `csharp-unity-patterns`, `unity-editor-cli`, `unity-mcp-guide`, `unity-modding-bepinex`, `unity-editor-extensions`
- **Gedeeld:** `game-design-principles`, `level-design`, `audio-design`, `pixel-art-guide`, `pixellab-guide`, `ui-design-games`

---

## AGENT TEAMS — Echte Parallelle Agents

Dit project gebruikt **Claude Code Agent Teams** (TeamCreate/SendMessage/Task met team_name). Agents zijn GEEN gesimuleerde rollen — het zijn echte separate processen.

### Team Structuur
Bij het starten van een game development sessie, maak een team aan:

```
TeamCreate: team_name = "gamedev-<gamenaam>"
```

Spawn dan teammates via `Task` tool met `team_name` parameter:

| Teammate | subagent_type | Rol |
|----------|--------------|-----|
| `artist` | general-purpose | Pixel art via PixelLab MCP + Python/Pillow |
| `developer` | general-purpose | GDScript, scenes, systemen via Godot MCP |
| `designer` | general-purpose | Mechanics, levels, balancing |

**Spawn minstens 3 teammates** (artist, developer, designer) voor elke keep-working sessie. Meer is beter — parallelle agents = snellere voortgang.

### Teammate Spawn Instructies
Elke teammate krijgt bij spawning:
1. Verwijzing naar hun agent definitie: `Claude/agents/<rol>.md`
2. Het actieve project pad: `Games/<GameNaam>/`
3. Relevante docs: GDD, style guide, asset catalog
4. Specifieke taken uit de task list
5. **Expliciete instructie om documentatie bij te houden** (zie Documentatie sectie)

### Team Communicatie
- `SendMessage type="message"` voor directe communicatie tussen teammates
- `SendMessage type="broadcast"` ALLEEN voor kritieke team-brede mededelingen
- Taken via gedeelde task list (`~/.claude/tasks/gamedev-<gamenaam>/`)
- Teammates claimen zelf taken uit de lijst
- **Agents communiceren DIRECT met elkaar** — niet alleen via de lead
  - Designer → Artist: "maak dit asset"
  - Designer → Developer: "implementeer dit design"
  - Artist → Developer: "asset klaar, integreer in scene"
  - Developer → Designer: "heb design-input nodig voor X"

### Team Lifecycle
1. `TeamCreate` bij sessiestart
2. Spawn teammates naar behoefte
3. Maak taken aan en laat teammates ze claimen
4. Coördineer via messages
5. `SendMessage type="shutdown_request"` als team klaar is
6. `TeamDelete` om op te ruimen

---

## SUPERPOWERS INTEGRATIE

De **superpowers** plugin is geïnstalleerd. Gebruik deze skills actief:

| Superpowers Skill | Wanneer gebruiken |
|-------------------|-------------------|
| `brainstorm` | Bij concept fase van een nieuwe game — Socratisch design gesprek |
| `write-plan` | Voor elke significante feature — gedetailleerd implementatieplan |
| `execute-plan` | Plan uitvoeren in batches met review checkpoints |
| `dispatching-parallel-agents` | 2+ onafhankelijke taken → parallelle subagents |
| `systematic-debugging` | Game crashes of bugs — gestructureerd debuggen |
| `test-driven-development` | Nieuwe systemen bouwen met TDD aanpak |

### Workflow Combinatie
- `/gamedev:new-game` → `brainstorm` → `write-plan` → `execute-plan`
- Bug gevonden → `systematic-debugging`
- Meerdere onafhankelijke features → `dispatching-parallel-agents`

---

## GODOT MCP — Directe Engine Integratie

De **Godot MCP** (`@coding-solo/godot-mcp`) geeft directe toegang tot de Godot Engine:

| Capability | Wat het doet |
|------------|-------------|
| Run/Stop project | Game starten en stoppen vanuit Claude Code |
| Scene operaties | Nodes toevoegen, sprites laden, scenes opslaan |
| Debug capture | Console output en errors real-time opvangen |
| Project analyse | Structuur en metadata inspecteren |

**Referentie:** `Claude/skills/godot-mcp-guide.md`

De Godot MCP vervangt grotendeels `run_game.py` en `scene_builder.py` — gebruik het als primaire tool. Val terug op Python scripts als backup.

---

## LIVE DEVELOPMENT LOOP

Het hart van de workflow:
1. Gebruiker geeft instructie
2. De juiste teammate voert uit (of lead als solo)
3. Game herstarten via **Godot MCP** (run project) of `run_game.py`
4. Debug output opvangen via **Godot MCP** (capture console)
5. Gebruiker ziet resultaat en geeft feedback
6. Herhaal

### Regels
- **Kleine iteraties** — Liever 5 kleine aanpassingen dan 1 grote
- **Nooit overschrijven zonder waarschuwing**
- **Altijd bevestigen voor grote wijzigingen** — Presenteer eerst een plan
- **Error recovery** — Crash? Analyseer, fix, herstart automatisch
- **Snelle feedback** — Na elke wijziging korte samenvatting

---

## PIXEL ART — Twee Methoden

### PixelLab MCP (AI Generatie)
- **MCP Server:** `pixellab` — AI pixel art generatie
- **Gebruik voor:** Characters, tilesets, map objecten, animaties
- **Referentie:** `Claude/skills/pixellab-guide.md`
- **API Key nodig:** Configureer via `claude mcp add pixellab ...` (zie setup instructies)

### Python/Pillow (Programmatisch)
- Scripts in `Claude/scripts/art/`
- **Gebruik voor:** UI elementen, effecten, precieze pixel controle, previews, palet management

### Beide methoden volgen dezelfde regels:
- **Iteratief proces**: concept → preview → feedback → revisie → goedkeuring
- **NOOIT** een asset als final markeren zonder expliciete gebruikergoedkeuring
- Altijd nearest-neighbor scaling (geen anti-aliasing)
- Houd je aan het project kleurenpalet
- Download PixelLab assets en sla ze lokaal op in het project

### Godot Pixel Art Settings (KRITIEK)
- Texture filter: **Nearest** (NOOIT Linear)
- Stretch mode: `viewport`
- Stretch aspect: `keep`
- Mipmaps: **uitgeschakeld**
- Import files: via `import_fixer.py`

---

## DOCUMENTATIE — VERPLICHT

**Elke actie die het project verandert MOET gedocumenteerd worden.** Dit is niet optioneel.

### Sessie Log (`docs/session-log.md`)
Werk dit bij na **elke significante actie**:
```markdown
### [Tijdstip] — [Korte beschrijving]
- **Wat:** [Wat is er veranderd]
- **Waarom:** [Reden/instructie van gebruiker]
- **Door:** [Welke agent/teammate]
- **Bestanden:** [Lijst van gewijzigde bestanden]
- **Status:** [Resultaat — werkt/bug/needs review]
```

### Game Design Document (`docs/gdd.md`)
- Update bij **elke design beslissing** (nieuwe mechanic, gewijzigde balancing, etc.)
- Vermeld datum en reden van wijziging
- Houd een changelog sectie bij onderaan

### Art Style Guide (`docs/art-style-guide.md`)
- Update bij stijlwijzigingen
- Documenteer palette changes met reden

### Asset Catalog (`docs/asset-catalog.md`)
- Update bij **elke nieuwe asset of statuswijziging**
- Status altijd actueel: ⏳ Todo → 📝 Concept → 🔄 Review → ✅ Final

### Todo & Bugs (`docs/todo.md`)
- Nieuwe taken toevoegen als ze ontdekt worden
- Bugs loggen met reproductie stappen
- Afvinken als opgelost

### Documentatie Regels
1. **Geen actie zonder log** — Als het niet gedocumenteerd is, is het niet gebeurd
2. **Keuzes uitleggen** — Log niet alleen WAT maar ook WAAROM
3. **Bugs direct loggen** — Elke crash of onverwacht gedrag meteen in todo.md
4. **Voortgang bijhouden** — Aan het eind van elke sessie een samenvattend overzicht
5. **Teammates documenteren mee** — Elke teammate is verantwoordelijk voor het loggen van zijn eigen acties in de session log

---

## KEEP WORKING MODE — Autonome Ontwikkeling

Start met `/gamedev:keep-working` — het team werkt dan continu in een loop:

```
ASSESS → PLAN → ASSIGN → EXECUTE → REVIEW → TEST → DOCUMENT → REPORT → REPEAT
```

- **Focus opties:** `focus:art`, `focus:gameplay`, `focus:levels`, `focus:ui`, `focus:story`, `focus:polish`
- **Reschedule:** `reschedule:on` om bij de volgende sessie automatisch verder te gaan
- **Stop:** `/gamedev:keep-working:stop` of zeg "stop"

De Game Director (lead) orkestreert alles: prioriteert op impact, wijst taken toe, reviewt werk, test de game, en documenteert alles automatisch.

### KEEP WORKING GEDRAGSREGELS (altijd actief tijdens keep-working)

Wanneer keep-working actief is en een teammate idle gaat of een "CYCLUS KLAAR" bericht stuurt:

1. **NOOIT concluderen dat het werk "af" is.** Een game is nooit af.
2. **NOOIT het team opruimen** (geen TeamDelete, geen shutdown_request).
3. **NOOIT de gebruiker vragen wat ze willen doen.**
4. **WEL:** Lees docs, zoek gaten, schrijf 5+ nieuwe taken in `docs/backlog.md`, stuur de teammate weer aan het werk via SendMessage.
5. **`docs/backlog.md`** is het centrale coördinatiebestand — houd het altijd gevuld.
6. De ketting is: teammate werkt → idle → lead plant nieuwe taken → stuurt message → teammate werkt → ... (∞)

---

## PROJECT TEMPLATES

Bij het aanmaken van een nieuw project worden uitgebreide templates meegeleverd:

| Template | Doel |
|----------|------|
| `game-scenarios-template.md` | Gameplay loops, encounters, exploratie, items |
| `map-design-template.md` | Wereld structuur, gebieden, kamers, tiles, objecten, NPC's |
| `ui-design-template.md` | HUD, menu's, inventory, dialoog systeem, feedback |
| `asset-registry-template.md` | Uitgebreide asset catalogus met ID systeem |
| `items-database-template.md` | Items, equipment, loot tables, shops, balancing |

Templates staan in `Claude/templates/`.

---

## Commands
Custom gamedev commands: `/gamedev:*` — zie `.claude/commands/` voor definities.
Typ `/gamedev:help` voor een volledig overzicht.
