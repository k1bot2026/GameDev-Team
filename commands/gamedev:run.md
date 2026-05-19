# Start/herstart de game

Start of herstart de huidige game in Godot voor live preview.

## Wat te doen
1. Bepaal welk game project actief is (argument, of vraag gebruiker): $ARGUMENTS
2. Start de game:
   ```bash
   python3 /Volumes/ProjectData/GameDev/Claude/scripts/project/run_game.py restart --name "<GameNaam>"
   ```
3. Meld dat de game draait en wat de gebruiker zou moeten zien
4. **Log in session-log.md**: "Game (her)gestart — reden: [kort]"

## Als de game crasht
1. Bekijk de stderr output
2. Analyseer de fout
3. Fix het probleem
4. Herstart automatisch
5. **Log de crash en fix in `docs/todo.md` en `docs/session-log.md`**
