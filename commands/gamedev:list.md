# Lijst alle game projecten

Toon alle game projecten met hun status.

## Wat te doen
1. Scan `GameDev/Games/` voor alle submappen met een `project.godot`
2. Voor elk project, lees kort:
   - `docs/gdd.md` voor naam en genre
   - `docs/todo.md` voor open taken count
   - `docs/asset-catalog.md` voor asset count
3. Check of er games draaien: `python3 /Volumes/ProjectData/GameDev/Claude/scripts/project/run_game.py status`
4. Presenteer als tabel:
   | Project | Genre | Assets | Open Taken | Status |
