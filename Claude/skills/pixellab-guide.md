# PixelLab MCP — AI Pixel Art Generatie

## Overzicht
PixelLab is een AI-dienst die pixel art genereert via een MCP server. Het kan characters, tilesets, objecten en animaties maken — direct vanuit Claude Code.

**MCP Server:** `pixellab` (HTTP transport naar `https://api.pixellab.ai/mcp`)

## Wanneer PixelLab gebruiken vs Python/Pillow

| Situatie | Gebruik |
|----------|---------|
| Complexe characters met meerdere richtingen | **PixelLab** `create_character` |
| Walk/run/idle animaties | **PixelLab** `animate_character` |
| Terrein tilesets (wang tiles) | **PixelLab** `create_topdown_tileset` |
| Platformer tilesets | **PixelLab** `create_sidescroller_tileset` |
| Isometrische tiles | **PixelLab** `create_isometric_tile` |
| Map objecten (bomen, stenen, etc.) | **PixelLab** `create_map_object` |
| Exacte pixel-level controle nodig | **Python/Pillow** scripts |
| UI elementen (health bars, buttons) | **Python/Pillow** `ui_builder.py` |
| Custom effecten (explosies, vonken) | **Python/Pillow** `effect_gen.py` |
| Palet aanpassen/valideren | **Python/Pillow** `palette_manager.py` |
| Preview images voor review | **Python/Pillow** `preview_gen.py` |

**Vuistregel:** PixelLab voor complexe visuele assets (characters, tilesets, objecten), Python/Pillow voor precieze controle en UI/effecten.

## Beschikbare Tools

### Characters

#### `create_character`
Maak een character met meerdere richtingen.

| Parameter | Type | Default | Beschrijving |
|-----------|------|---------|-------------|
| `description` | string | vereist | Character beschrijving |
| `body_type` | string | "humanoid" | "humanoid" of "quadruped" |
| `template` | string | - | Voor quadruped: bear, cat, dog, horse, lion |
| `n_directions` | int | 4 | 4 of 8 richtingen |
| `size` | int | 48 | Canvas grootte in pixels |
| `proportions` | string | "default" | chibi, cartoon, stylized, realistic_male, realistic_female, heroic |
| `outline` | string | - | Outline stijl |
| `shading` | string | - | Schaduw stijl |
| `detail` | string | - | Detail niveau |
| `view` | string | "low top-down" | Perspectief |

**Retourneert:** `character_id` (UUID)

#### `animate_character`
Voeg animaties toe aan een bestaand character.

| Parameter | Type | Beschrijving |
|-----------|------|-------------|
| `character_id` | string | UUID van het character |
| `template_animation_id` | string | Animatie type (walk, run, idle, etc.) |
| `action_description` | string | Optioneel: specifieke aanpassingen |
| `directions` | array | Optioneel: welke richtingen animeren |
| `confirm_cost` | boolean | Kostenbevestiging |

#### `get_character` / `list_characters` / `delete_character`
Ophalen, lijst tonen, of verwijderen van characters.

### Tilesets — Top-Down

#### `create_topdown_tileset`
Maak een 16-tile Wang tileset voor terrein transities.

| Parameter | Type | Default | Beschrijving |
|-----------|------|---------|-------------|
| `lower_description` | string | vereist | Onderste terrein (bijv. "ocean", "dirt") |
| `upper_description` | string | vereist | Bovenste terrein (bijv. "beach", "grass") |
| `transition_size` | float | 0.0 | 0=scherp, 0.25=medium, 0.5=breed |
| `transition_description` | string | - | Custom randstijl |
| `tile_size` | dict | {w:16,h:16} | Pixel afmetingen |
| `view` | string | - | "high top-down" (RTS) of "low top-down" (RPG) |
| `lower_base_tile_id` | string | - | Chain met vorig tileset |
| `upper_base_tile_id` | string | - | Chain met vorig tileset |

**Chaining:** Gebruik `lower_base_tile_id`/`upper_base_tile_id` van voltooide tilesets om visueel consistente terreinen te bouwen.

### Tilesets — Sidescroller

#### `create_sidescroller_tileset`
Maak 16 platform tiles voor 2D platformers.

| Parameter | Type | Default | Beschrijving |
|-----------|------|---------|-------------|
| `lower_description` | string | vereist | Platform materiaal (stone, wood, etc.) |
| `transition_description` | string | vereist | Top decoratie (grass, moss, snow, etc.) |
| `transition_size` | float | 0.0 | Decoratie intensiteit |
| `tile_size` | dict | {w:16,h:16} | Pixel afmetingen |
| `base_tile_id` | string | - | Stijl referentie |
| `outline` | string | - | Outline stijl |

### Isometrische Tiles

#### `create_isometric_tile`
Maak individuele isometrische tiles.

| Parameter | Type | Default | Beschrijving |
|-----------|------|---------|-------------|
| `description` | string | vereist | Tile beschrijving |
| `size` | int | 32 | Pixel grootte (32 aanbevolen) |
| `tile_shape` | string | - | "thin" (~10%), "thick" (~25%), "block" (~50%) |
| `outline` | string | - | "lineless" of "single color" |
| `seed` | int | - | Voor consistente stijl over meerdere tiles |

### Map Objecten

#### `create_map_object`
Maak objecten met transparante achtergrond voor game maps.

| Parameter | Type | Default | Beschrijving |
|-----------|------|---------|-------------|
| `description` | string | vereist | Object beschrijving |
| `width` | int | - | Breedte in pixels |
| `height` | int | - | Hoogte in pixels |
| `view` | string | "high top-down" | Perspectief |
| `outline` | string | - | Outline stijl |
| `background_image` | object | - | Achtergrond referentie |

**Let op:** Map objecten worden na 8 uur automatisch verwijderd. Download ze tijdig!

## Workflow Patronen

### Nieuw Character Maken
```
1. create_character(description="knight with blue armor", size=32, n_directions=4, proportions="chibi")
2. Wacht op verwerking (2-5 minuten)
3. get_character(character_id) → download PNG
4. animate_character(character_id, template_animation_id="walk")
5. animate_character(character_id, template_animation_id="idle")
6. Download animatie sprite sheets
7. Importeer in Godot met asset_importer.py
```

### Tileset Keten Bouwen
```
1. create_topdown_tileset(lower="ocean", upper="beach") → tileset_1
2. get_topdown_tileset(tileset_1) → krijg base_tile_ids
3. create_topdown_tileset(lower="beach", upper="grass", lower_base_tile_id=beach_tile_id)
4. Etc. → consistent terrein systeem
```

### Platformer Levels
```
1. create_sidescroller_tileset(lower="stone brick", transition="moss") → base tileset
2. create_sidescroller_tileset(lower="stone brick", transition="snow", base_tile_id=...) → variant
3. Download en importeer in Godot TileMap
```

## Belangrijk

- **Non-blocking:** Alle create operaties retourneren meteen een ID. Gebruik `get_*` om status te checken.
- **Verwerkingstijd:** Typisch 2-5 minuten per asset.
- **Downloads:** Geen auth nodig voor download URLs — deel ze vrij.
- **Kosten:** PixelLab verbruikt credits per generatie. `confirm_cost` parameter bij animaties.
- **Opslag:** Map objecten worden na 8 uur verwijderd. Download meteen!
- **Consistentie:** Gebruik chaining (base_tile_id) voor visuele samenhang.

## Setup

De MCP server is geconfigureerd in `.claude.json`:
```
pixellab: https://api.pixellab.ai/mcp (HTTP transport)
```

**API Key instellen:**
1. Ga naar https://www.pixellab.ai en log in
2. Kopieer je API key
3. Draai: `claude mcp add pixellab https://api.pixellab.ai/mcp -t http -H "Authorization: Bearer JOUW_KEY"`
