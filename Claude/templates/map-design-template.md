# Map Design — [GameNaam]

## Overzicht
Dit document beschrijft de volledige kaart/level structuur van het spel.

---

## Wereld Structuur

### Type: [Open world / Hub-and-spoke / Linear / Metroidvania / Procedural]

### Wereld Kaart
```
[ASCII of beschrijving van de overall structuur]
Voorbeeld:
  [Dorp] ──── [Bos] ──── [Berg]
     │                      │
  [Grot]                [Kasteel]
     │                      │
  [Meer] ──── [Moeras] ── [Toren]
```

### Voortgangs-gating
- **Hoe wordt voortgang gecontroleerd?** [Keys, abilities, story events, bosses]
- **Backtracking:** [Kan/moet de speler terugkeren?]

---

## Gebieden

### Gebied 1: [Naam]

#### Overzicht
- **Thema:** [bijv. mysterieus bos, verlaten mijn]
- **Sfeer:** [Kleuren, licht, muziek, geluid]
- **Doel:** [Wat moet de speler hier bereiken?]
- **Moeilijkheid:** [1-10 schaal]

#### Layout
```
[ASCII layout of beschrijving]
Voorbeeld:
┌──────────────────────────┐
│  Start ► Pad ► Splitsing │
│                 ↙    ↘   │
│           Grot    Brug   │
│            ↓        ↓    │
│         Schat    Boss    │
└──────────────────────────┘
```

#### Kamers/Secties

| # | Naam | Type | Vijanden | Items | Puzzels | Geheimen |
|---|------|------|----------|-------|---------|----------|
| 1 | Ingang | Corridor | 2x Slime | Potion | - | Verborgen muur |
| 2 | Hal | Arena | 4x Skeleton | Sword | Drukplaat | - |
| 3 | Boss Room | Boss | Dragon | Key | - | Hidden chest |

#### Tiles Nodig
- **Vloer:** [Steen, gras, hout, etc. + variaties]
- **Muur:** [Rand, hoek, T-stuk, deur]
- **Decoratie:** [Fakkels, planten, rotsen, etc.]
- **Interactief:** [Deuren, kisten, hefbomen, ladders]
- **Transities:** [Naar andere gebieden]

#### Objecten & Props
| Object | Positie | Interactief? | Beschrijving |
|--------|---------|-------------|-------------|
| Chest | Kamer 3, rechts | Ja | Bevat Gold Key |
| Fakkel | Elke kamer, muren | Nee | Decoratie + licht |
| NPC | Kamer 1 | Ja | Geeft quest |

#### NPC's in dit Gebied
| NPC | Locatie | Rol | Dialoog |
|-----|---------|-----|---------|
| Oude Man | Ingang | Quest gever | "Zoek de sleutel..." |
| Handelaar | Kamer 2 | Shop | Verkoopt potions |

#### Vijand Placement
| Vijand | Kamer | Aantal | Patrol Pad | Moeilijkheid |
|--------|-------|--------|------------|-------------|
| Slime | 1 | 2 | Links-rechts | Makkelijk |
| Skeleton | 2 | 4 | Statisch | Medium |
| Dragon | 3 | 1 | Boss AI | Moeilijk |

---

### Gebied 2: [Naam]
[Zelfde structuur als hierboven]

---

## Tile Specificaties

### Tileset Overzicht
| Tileset | Formaat | Gebruik | Status |
|---------|---------|---------|--------|
| Overworld | 16x16 | Buitenwereld | ⏳ Todo |
| Dungeon | 16x16 | Kerkers/grotten | 📝 Concept |
| Village | 16x16 | Dorpen/huizen | ⏳ Todo |

### Autotile Configuratie
- **Terrein types:** [Gras, water, pad, rotsen, etc.]
- **Transities nodig:** [Gras→Water, Gras→Pad, etc.]
- **Variaties:** [Hoeveel random variaties per tile?]

---

## Speciale Kamers/Zones

### Safe Zones
- **Kenmerken:** [Geen vijanden, save point, shop]
- **Locaties:** [Waar in de wereld?]
- **Visuele indicatie:** [Hoe weet de speler dat het veilig is?]

### Secret Areas
| Geheim | Locatie | Hoe te vinden | Beloning |
|--------|---------|---------------|----------|
| Hidden room | Gebied 1, Kamer 2 | Bom op muur | Rare item |
| Underground | Gebied 2, buiten | Val door vloer | Shortcut |

### Boss Arenas
- **Vorm:** [Rechthoek, cirkel, multi-level]
- **Hazards:** [Lava, spikes, moving platforms]
- **Ruimte:** [Genoeg om te dodgen?]
- **Lock mechanism:** [Hoe wordt de speler opgesloten?]

---

## Map Objecten Inventaris

### Per Categorie
| Categorie | Objecten | Prioriteit |
|-----------|----------|-----------|
| Natuur | Bomen, struiken, rotsen, bloemen, paddestoelen | Hoog |
| Gebouwen | Huizen, winkels, tempel, ruïnes | Hoog |
| Interactief | Kisten, deuren, hefbomen, save points | Hoog |
| Decoratie | Fakkels, borden, standbeelden, vlaggen | Medium |
| Effecten | Water animatie, vuur, rook, lichtstralen | Medium |
| Verborgen | Geheime muren, valstrikken, portalen | Laag |

---

## Changelog
- [Datum] — [Wijziging] — [Reden]
