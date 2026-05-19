# PixelLab Setup Instructies

## Stap 1: Account aanmaken
1. Ga naar https://www.pixellab.ai
2. Klik op "Sign In" (rechtsboven)
3. Maak een account aan of log in met Google/GitHub

## Stap 2: API Key ophalen
1. Na inloggen, ga naar je account/API instellingen
2. Kopieer je API key (begint meestal met `sk-` of een vergelijkbaar formaat)

## Stap 3: MCP Server configureren
Draai dit commando in je terminal:

```bash
claude mcp add pixellab https://api.pixellab.ai/mcp -t http -H "Authorization: Bearer JOUW_API_KEY_HIER"
```

Vervang `JOUW_API_KEY_HIER` met je echte API key.

## Stap 4: Verifiëren
Start Claude Code opnieuw. De PixelLab tools zouden nu beschikbaar moeten zijn.
Test met:
```
Maak een test character met PixelLab: create_character met beschrijving "simple knight"
```

## Huidige Status
De MCP server is al geconfigureerd in `.claude.json` maar heeft nog een geldige API key nodig.
Het huidige bestand staat in: `/Volumes/ProjectData/GameDev/.claude.json`

## Prijzen
PixelLab werkt op een credit systeem. Check https://www.pixellab.ai/pricing voor actuele prijzen.
- Characters: ~1-2 credits per generatie
- Tilesets: ~1-2 credits per tileset
- Animaties: ~1-2 credits per animatie
- Map objecten: ~1 credit per object
