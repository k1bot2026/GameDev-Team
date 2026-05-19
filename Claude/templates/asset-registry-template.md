# Asset Registry — [GameNaam]

## Overzicht
Centraal register van ALLE visuele en audio assets in het project.

---

## Characters

### Speelbaar
| ID | Naam | Formaat | Richtingen | Animaties | Palet | Status |
|----|------|---------|-----------|-----------|-------|--------|
| CH-001 | Player | 32x32 | 4 | idle, walk, run, attack, hurt, death | Main | ⏳ |

### NPC's
| ID | Naam | Formaat | Richtingen | Animaties | Locatie | Status |
|----|------|---------|-----------|-----------|---------|--------|
| NPC-001 | Dorpeling | 32x32 | 4 | idle, walk | Dorp | ⏳ |
| NPC-002 | Handelaar | 32x32 | 1 (south) | idle | Shop | ⏳ |

### Vijanden
| ID | Naam | Formaat | Richtingen | Animaties | HP | ATK | Gebied | Status |
|----|------|---------|-----------|-----------|-----|------|--------|--------|
| EN-001 | Slime | 16x16 | 4 | idle, move, attack, hurt, death | 10 | 3 | Bos | ⏳ |
| EN-002 | Skeleton | 32x32 | 4 | idle, walk, attack, hurt, death | 25 | 7 | Dungeon | ⏳ |

### Bosses
| ID | Naam | Formaat | Fasen | Animaties | HP | Gebied | Status |
|----|------|---------|-------|-----------|-----|--------|--------|
| BOSS-001 | Dragon | 64x64 | 3 | idle, attack1, attack2, attack3, hurt, death | 200 | Kasteel | ⏳ |

---

## Tilesets

### Overzicht
| ID | Naam | Tile Size | Tiles | Type | Autotile? | Gebied | Status |
|----|------|-----------|-------|------|-----------|--------|--------|
| TS-001 | Overworld Gras | 16x16 | 47 | Top-down | Ja (blob) | Buiten | ⏳ |
| TS-002 | Overworld Water | 16x16 | 16 | Top-down | Ja (wang) | Buiten | ⏳ |
| TS-003 | Dungeon Steen | 16x16 | 47 | Top-down | Ja (blob) | Dungeon | ⏳ |

### Terrein Transities
| Van | Naar | Transitie ID | Status |
|-----|------|-------------|--------|
| Gras | Water | TT-001 | ⏳ |
| Gras | Pad | TT-002 | ⏳ |
| Steen | Lava | TT-003 | ⏳ |

---

## Map Objecten

| ID | Naam | Formaat | Interactief | Animatie | Gebruik | Status |
|----|------|---------|-------------|----------|---------|--------|
| OBJ-001 | Boom (eik) | 32x48 | Nee | Nee | Decoratie buiten | ⏳ |
| OBJ-002 | Schatkist | 16x16 | Ja | Open/dicht | Loot container | ⏳ |
| OBJ-003 | Deur | 16x32 | Ja | Open/dicht | Toegang | ⏳ |
| OBJ-004 | Save Point | 16x16 | Ja | Glow loop | Opslaan | ⏳ |

---

## Items & Icons

| ID | Naam | Formaat | Type | Effect | Locatie | Status |
|----|------|---------|------|--------|---------|--------|
| ITEM-001 | Health Potion | 16x16 | Consumable | +50 HP | Drops, Shops | ⏳ |
| ITEM-002 | Iron Sword | 16x16 | Weapon | ATK +5 | Chest, Shop | ⏳ |
| ITEM-003 | Gold Key | 16x16 | Key Item | Opent gouden deur | Dungeon Boss | ⏳ |

---

## UI Assets

| ID | Naam | Formaat | States | Type | Status |
|----|------|---------|--------|------|--------|
| UI-001 | Health Bar | 64x8 | 10 fill levels | Bar | ⏳ |
| UI-002 | Button | 48x16 | Normal/Hover/Pressed | 9-slice | ⏳ |
| UI-003 | Panel | 96x64 | Normal | 9-slice | ⏳ |
| UI-004 | Dialog Box | 256x64 | Normal | 9-slice | ⏳ |
| UI-005 | Inventory Slot | 18x18 | Empty/Filled/Selected | Sprite | ⏳ |

---

## Effecten

| ID | Naam | Formaat | Frames | Loop? | Gebruik | Status |
|----|------|---------|--------|-------|---------|--------|
| FX-001 | Explosie | 32x32 | 8 | Nee | Vijand dood | ⏳ |
| FX-002 | Zwaard Slash | 32x32 | 4 | Nee | Player attack | ⏳ |
| FX-003 | Heal Sparkle | 16x16 | 6 | Nee | Potion gebruik | ⏳ |
| FX-004 | Stof Wolkje | 16x16 | 4 | Nee | Lopen/landen | ⏳ |

---

## Audio

### Muziek
| ID | Naam | Formaat | Loop? | Gebruik | Status |
|----|------|---------|-------|---------|--------|
| MUS-001 | Title Theme | .ogg | Ja | Title screen | ⏳ |
| MUS-002 | Overworld | .ogg | Ja | Buiten levels | ⏳ |
| MUS-003 | Dungeon | .ogg | Ja | Dungeon levels | ⏳ |
| MUS-004 | Boss Battle | .ogg | Ja | Boss fights | ⏳ |

### Geluidseffecten
| ID | Naam | Formaat | Gebruik | Status |
|----|------|---------|---------|--------|
| SFX-001 | Sword Swing | .wav | Player attack | ⏳ |
| SFX-002 | Hit Enemy | .wav | Schade aan vijand | ⏳ |
| SFX-003 | Player Hurt | .wav | Speler geraakt | ⏳ |
| SFX-004 | Item Pickup | .wav | Item verzameld | ⏳ |
| SFX-005 | Menu Select | .wav | Menu navigatie | ⏳ |
| SFX-006 | Door Open | .wav | Deur openen | ⏳ |

---

## Status Legenda
- ⏳ Todo — Nog niet begonnen
- 📝 Concept — Eerste versie gemaakt, wacht op review
- 🔄 Review — In review, feedback verwerken
- ✅ Final — Goedgekeurd en geïntegreerd in Godot
- ❌ Rejected — Afgekeurd, moet opnieuw

## Statistieken
- **Totaal assets:** [auto-count]
- **Final:** [count] ([percentage]%)
- **In progress:** [count]
- **Todo:** [count]

---

## Changelog
- [Datum] — [Wijziging]
