# UI/UX Design — [GameNaam]

## Overzicht
Dit document beschrijft alle user interface elementen en de gebruikerservaring.

---

## Scherm Overzicht

### Schermen in het Spel
```
[Title Screen] → [Main Menu] → [Game]
                      ↓             ↓
                 [Settings]    [Pause Menu]
                 [Credits]     [Inventory]
                               [Map]
                               [Dialog]
                               [Shop]
                               [Game Over]
                               [Level Complete]
```

---

## HUD (Heads-Up Display)

### Layout
```
┌─────────────────────────────────────────────┐
│ ❤❤❤ HP: 45/100    [Item1][Item2]   💰 523  │
│ ⭐ MP: 30/50                        🗝 x3   │
│                                             │
│                                             │
│              GAME VIEWPORT                  │
│                                             │
│                                             │
│                                             │
│                                     [Mini]  │
│                                     [Map ]  │
│ [Quest: Vind de sleutel...]                 │
└─────────────────────────────────────────────┘
```

### HUD Elementen
| Element | Positie | Altijd zichtbaar? | Beschrijving |
|---------|---------|-------------------|-------------|
| Health bar | Links-boven | Ja | Huidige/max HP |
| Mana bar | Links-boven, onder HP | Ja (als mana actief) | Huidige/max MP |
| Gold/Currency | Rechts-boven | Ja | Geld teller |
| Quick items | Boven-midden | Ja | 2-4 snelle item slots |
| Mini-map | Rechts-onder | Optioneel (toggle) | Kleine kaart |
| Quest tracker | Links-onder | Ja | Huidige quest hint |
| Boss HP | Boven-midden | Alleen bij boss | Boss health bar |

### Feedback Elementen
| Feedback | Trigger | Visueel | Duur |
|----------|---------|---------|------|
| Damage genomen | Speler geraakt | Scherm flits rood, HP shake | 0.2s |
| Damage gegeven | Vijand geraakt | Damage number popup | 0.5s |
| Item opgepakt | Item collect | Item naam + icoon popup | 1.5s |
| Level up | XP threshold | Gouden flash + tekst | 2s |
| Low health | HP < 25% | Pulserende rode rand | Continu |
| Quest update | Quest voortgang | Tekst notificatie | 2s |

---

## Menu's

### Main Menu
```
┌─────────────────────────┐
│       [GAME TITEL]      │
│                         │
│     ► Nieuw Spel        │
│       Laden             │
│       Instellingen      │
│       Credits           │
│       Afsluiten         │
│                         │
│   [Versie 0.1]          │
└─────────────────────────┘
```

### Pause Menu
```
┌─────────────────────────┐
│       GEPAUZEERD        │
│                         │
│     ► Doorgaan          │
│       Inventory         │
│       Kaart             │
│       Instellingen      │
│       Opslaan           │
│       Hoofdmenu         │
│                         │
└─────────────────────────┘
```

### Inventory Scherm
```
┌──────────────────────────────────────────────┐
│ INVENTORY                              [X]   │
│ ┌────────┐ ┌────────────────────────────────┐│
│ │[Wapen ]│ │ ┌──┐┌──┐┌──┐┌──┐┌──┐┌──┐     ││
│ │[Armor ]│ │ │  ││  ││  ││  ││  ││  │     ││
│ │[Items ]│ │ ┌──┐┌──┐┌──┐┌──┐┌──┐┌──┐     ││
│ │[Quest ]│ │ │  ││  ││  ││  ││  ││  │     ││
│ │[Key   ]│ │ ┌──┐┌──┐┌──┐┌──┐┌──┐┌──┐     ││
│ └────────┘ │ │  ││  ││  ││  ││  ││  │     ││
│            └────────────────────────────────┘│
│ ┌────────────────────────────────────────────┐│
│ │ [Item Naam]                                ││
│ │ [Beschrijving van het geselecteerde item]  ││
│ │ ATK: +5  DEF: +0  SPD: +2                 ││
│ │ [Gebruik] [Weggooi] [Uitrusten]            ││
│ └────────────────────────────────────────────┘│
└──────────────────────────────────────────────┘
```

---

## Dialoog Systeem

### Dialoog Box
```
┌─────────────────────────────────────────────┐
│                                             │
│              GAME VIEWPORT                  │
│                                             │
├─────────────────────────────────────────────┤
│ ┌────┐                                     │
│ │NPC │ "Welkom in ons dorp, reiziger.       │
│ │icon│  Het is hier al lang niet veilig..." │
│ └────┘                                  [▼] │
├─────────────────────────────────────────────┤
│  ► "Wat is er gebeurd?"                     │
│    "Ik ben op zoek naar de tempel."         │
│    "Tot ziens."                              │
└─────────────────────────────────────────────┘
```

### Dialoog Flow
- **Typewriter effect:** Tekst verschijnt letter voor letter
- **Skip:** Druk op actie-knop om tekst direct te tonen
- **Keuzes:** Max 3-4 opties, geselecteerd met pijltjes
- **NPC portret:** 32x32 of 48x48 pixel art icoon

---

## UI Elementen Inventaris

### Benodigde Assets
| Element | Formaat | States | Prioriteit | Status |
|---------|---------|--------|-----------|--------|
| Health bar | 64x8 | Full → Empty (10 stappen) | Hoog | ⏳ |
| Mana bar | 64x8 | Full → Empty (10 stappen) | Hoog | ⏳ |
| Button | 48x16 | Normal, Hover, Pressed, Disabled | Hoog | ⏳ |
| Panel frame | 9-slice | Normal | Hoog | ⏳ |
| Dialog box | 9-slice | Normal | Hoog | ⏳ |
| Inventory slot | 18x18 | Empty, Filled, Selected | Hoog | ⏳ |
| Item icons | 16x16 | Per item | Medium | ⏳ |
| Cursor | 16x16 | Normal, Click, Hover | Medium | ⏳ |
| Mini-map frame | 64x64 | Normal | Laag | ⏳ |
| Notification bg | 9-slice | Normal, Fade | Laag | ⏳ |

---

## Navigatie & Controls

### Menu Navigatie
- **Pijltjes / WASD:** Selectie verplaatsen
- **Enter / Z / Space:** Bevestigen
- **Escape / X:** Annuleren / Terug
- **Tab / I:** Inventory openen/sluiten

### Visuele Feedback bij Navigatie
- **Geselecteerd item:** Highlight kleur + pijl indicator
- **Bevestiging:** Kort flash/pulse effect
- **Annulering:** Subtiel shake effect
- **Niet beschikbaar:** Grayed out + error geluid

---

## Responsiviteit & Schaling
- **Basis resolutie:** [320x180 / 384x216 / 640x360]
- **Schaling:** Nearest-neighbor, integer scaling
- **UI schaal:** UI schaalt mee met viewport
- **Font:** Pixel font, [hoogte] px

---

## Changelog
- [Datum] — [Wijziging] — [Reden]
