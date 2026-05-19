# Game Bouwen/Exporteren

Exporteer de game voor een specifiek platform.

## Wat te doen
1. Vraag voor welk platform (als niet gespecificeerd):
   - macOS
   - Windows
   - Linux
   - Web
2. Maak eerst een backup: `python3 Claude/scripts/project/backup_project.py create --name "<GameNaam>" --label "pre-build"`
3. Bouw de game: `python3 /Volumes/ProjectData/GameDev/Claude/scripts/project/build_game.py --name "<GameNaam>" --platform "<platform>"`
4. Rapporteer resultaat (succes/falen, bestandsgrootte, pad)

Argument (optioneel — platform): $ARGUMENTS
