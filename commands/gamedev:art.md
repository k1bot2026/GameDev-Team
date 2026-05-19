# Pixel Art Opdracht

Geef de Artist agent een opdracht voor een nieuwe asset. Start het iteratieve art proces.

## Beschrijving van de opdracht
$ARGUMENTS

## Team Integratie
Als er een actief agent team draait (`gamedev-<gamenaam>`):
- Stuur de opdracht als taak naar de `artist` teammate via SendMessage
- Als er geen artist teammate is, spawn er een (zie `/gamedev:new-game` voor spawn instructies)

Als er GEEN actief team is, voer het zelf uit als lead.

## Wat te doen
1. Lees het Artist agent profiel: `Claude/agents/artist.md`
2. Lees de Art Style Guide: `Games/<GameNaam>/docs/art-style-guide.md`
3. Lees het kleurenpalet: `Games/<GameNaam>/assets/palette.json`

### Stap 1: Concept & Tool Keuze
- Analyseer de opdracht
- Bepaal: type asset, grootte, aantal frames (indien animatie), kleurgebruik
- **Kies de juiste tool** (zie `Claude/skills/pixellab-guide.md`):

| Asset Type | Tool |
|------------|------|
| Characters (player, NPC, vijand) | **PixelLab** `create_character` |
| Character animaties | **PixelLab** `animate_character` |
| Terrein tilesets (top-down) | **PixelLab** `create_topdown_tileset` |
| Platform tilesets (sidescroller) | **PixelLab** `create_sidescroller_tileset` |
| Map objecten (bomen, stenen, etc.) | **PixelLab** `create_map_object` |
| UI elementen (buttons, bars) | **Python/Pillow** `ui_builder.py` |
| Effecten (explosies, vonken) | **Python/Pillow** `effect_gen.py` |
| Eenvoudige sprites/icons | **Python/Pillow** `pixel_artist.py` |

- Bij PixelLab: gebruik parameters passend bij de art style guide (size, outline, shading, proportions)
- Bij Python/Pillow: gebruik het project-palet

### Stap 2: Preview Genereren
- Genereer preview met `preview_gen.py`
- Preview bevat: 1x origineel, 8x vergroot met grid, kleurenstrip, animatie strip
- Sla op in `Games/<GameNaam>/assets/previews/preview_<asset>_v1.png`
- Toon de preview aan de gebruiker (Read tool)

### Stap 3: Wacht op Feedback
- Presenteer de preview
- Leg design keuzes uit
- **Ga NIET verder zonder feedback**

### Stap 4: Itereer
- Verwerk feedback → nieuwe versie (v2, v3, etc.)
- Genereer vergelijkings-preview (oud vs nieuw)
- Herhaal tot goedkeuring

### Stap 5: Finalisatie (alleen na expliciete goedkeuring)
- Sla final asset op
- Maak .import file met `asset_importer.py`
- Update `docs/asset-catalog.md` — **VERPLICHT**
- Integreer in Godot project
- **Log in `docs/session-log.md`** — **VERPLICHT**

## Documentatie
Na afloop MOET bijgewerkt zijn:
- `docs/asset-catalog.md` — asset entry met status, versie, bestandspad
- `docs/session-log.md` — wat gemaakt, design keuzes, feedback verwerkt
- `docs/art-style-guide.md` — als er nieuwe stijlregels zijn ontdekt
