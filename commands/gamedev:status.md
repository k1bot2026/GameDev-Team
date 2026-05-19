# Project Status

Geef een volledig overzicht van het huidige game project.

## Wat te doen
1. Bepaal het actieve project (argument of vraag): $ARGUMENTS
2. Lees en presenteer een samenvatting van:
   - `Games/<GameNaam>/docs/gdd.md` — Concept en features overzicht
   - `Games/<GameNaam>/docs/session-log.md` — Laatste sessie activiteit
   - `Games/<GameNaam>/docs/asset-catalog.md` — Asset status
   - `Games/<GameNaam>/docs/todo.md` — Open taken en bugs
3. Check game status: `python3 Claude/scripts/project/run_game.py status --name "<GameNaam>"`
4. Check of er een actief agent team draait (kijk in `~/.claude/teams/gamedev-*`)

## Presenteer als statusrapport:

```
📊 PROJECT STATUS: <GameNaam>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎮 Concept: [genre, thema — 1 regel]
🟢/🔴 Game: [draait / gestopt]
👥 Team: [actief met X teammates / niet actief]

📋 Voortgang:
  ✅ [Afgeronde features]
  🔄 [In progress]
  ⏳ [Todo]

🎨 Assets: [X final / Y in review / Z todo]

🐛 Bugs: [X open bugs]

📝 Laatste activiteit:
  [Korte samenvatting van laatste session-log entries]

➡️ Aanbevolen volgende stappen:
  1. [stap]
  2. [stap]
```
