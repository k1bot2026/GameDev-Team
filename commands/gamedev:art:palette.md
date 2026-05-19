# Kleurenpalet Beheer

Bekijk of bewerk het kleurenpalet van het huidige project.

## Wat te doen
1. Lees het huidige palet: `Games/<GameNaam>/assets/palette.json`
2. Genereer een visuele weergave met `Claude/scripts/art/palette_manager.py`
3. Toon het palet aan de gebruiker
4. Als de gebruiker wijzigingen wil:
   - Pas het palet aan
   - Genereer nieuwe visualisatie
   - Check bestaande assets op palette compliance
   - Waarschuw als bestaande assets kleuren gebruiken die niet meer in het palet zitten
5. Sla het bijgewerkte palet op als `palette.json` en `palette.png`

Beschikbare referentie-paletten in `Claude/references/palettes/`:
- PICO-8 (16 kleuren)
- Endesga 32 (32 kleuren)
- Endesga 64 (64 kleuren)
- DawnBringer 32 (32 kleuren)

Argument (optioneel): $ARGUMENTS
