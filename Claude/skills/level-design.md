# Level Design Reference

## Fundamentals

### What Level Design Does
Level design is the bridge between game mechanics and player experience. A level determines:
- What challenges the player faces and in what order
- How the player learns and masters mechanics
- The emotional pacing of the experience
- How long the player engages with each section

### Core Principles
1. **Clarity**: the player should always know where to go and what to do (even if not how)
2. **Fairness**: every death or failure should feel like the player's mistake, not the designer's
3. **Variety**: alternate between challenge types, intensity levels, and gameplay modes
4. **Flow**: guide the player naturally through the space without explicit markers when possible
5. **Reward exploration**: optional paths should yield valuable or interesting content

---

## Pacing and Rhythm

### Intensity Mapping
Plan your level as a sequence of intensity beats:

```
Intensity
^
|  .       .  .         .
| . .     . .. .       . .
|.   .   .      .   . .   .
|     . .        . .       .
|      .          .
+---------------------------------> Progress
 Intro  Rise  Peak  Valley  Climax
```

### Rhythm Pattern
A well-paced level alternates:
- **Action** (combat, platforming challenges, time pressure)
- **Exploration** (safe movement, discovering secrets, resource gathering)
- **Story** (dialog, environmental narrative, set pieces)
- **Rest** (save points, shops, safe rooms, vistas)

### Section Length Guidelines
- Combat encounter: 15-45 seconds
- Exploration section: 30-90 seconds
- Safe room / rest: 10-30 seconds
- Full level: 3-10 minutes for action games, longer for exploration-heavy games
- Boss fight: 2-5 minutes

### Avoid Monotony
- Never repeat the same challenge type more than 3 times in a row
- Introduce new elements or twists every 2-3 minutes
- After an intense section, always provide a breathing room

---

## Teaching Mechanics Through Level Design

### The Four-Step Method

**1. Introduction (Safe)**
Present the mechanic with no danger. The player cannot fail.
```
Example: A gap with a moving platform. The player sees it move,
can study the timing, and the gap is not lethal (shallow pit, can retry).
```

**2. Practice (Low Stakes)**
The player uses the mechanic with minor consequences for failure.
```
Example: A series of three moving platforms over a pit.
Failure means falling to a lower path (not death) and retrying.
```

**3. Test (Full Stakes)**
Combine the mechanic with previously learned skills under real challenge.
```
Example: Moving platforms + enemies that shoot projectiles.
Must time jumps while dodging. Failure means death/checkpoint restart.
```

**4. Twist (Surprise)**
Apply the mechanic in an unexpected way or combine it with something new.
```
Example: A moving platform that the player must ride while fighting
a mini-boss, or platforms that change speed/direction mid-level.
```

### The "Kishōtenketsu" Structure
A four-act structure from Japanese design philosophy (used extensively by Nintendo):
1. **Ki (Introduction)**: present the idea simply
2. **Shō (Development)**: explore the idea with variations
3. **Ten (Twist)**: subvert expectations or combine with something new
4. **Ketsu (Conclusion)**: final challenge that tests full understanding

---

## Difficulty Progression

### Within a Single Level
- Start easy, ramp difficulty toward the end
- Place the hardest challenge just before the reward (boss, treasure, exit)
- Never place the hardest challenge at the very start
- First 10% of a level should re-establish mechanics from the previous level

### Across Levels
- Each level introduces at most one new mechanic or enemy type
- New mechanic + familiar challenges, then familiar mechanics + new challenges
- Difficulty dips slightly at the start of each new world/zone to give breathing room
- Optional hard content (secrets, bonus rooms) for skilled players who want more

### Difficulty Scaling Techniques
- Increase enemy count or variety
- Reduce safe space or reaction time
- Add environmental hazards
- Combine mechanics that were previously presented separately
- Reduce checkpoints / save points
- Add time pressure

---

## Visual Language (Guiding the Player)

### Directing Attention
Players look toward:
- **Light**: bright areas attract, dark areas suggest danger or secrets
- **Color contrast**: a red door in a grey dungeon draws the eye
- **Motion**: animated elements catch attention (torches, moving platforms, NPCs)
- **Leading lines**: paths, pipes, vines, light beams point toward objectives
- **Framing**: archways, corridors, and gaps frame the destination

### Signaling Danger
- Spikes, lava, thorns: universal danger signals
- Dark colors (red, purple, black) for hazardous areas
- Skulls, bones, warning signs for high-danger zones
- Particle effects (dripping acid, sparks) on damaging surfaces
- Sound cues: ominous ambient audio for danger zones

### Signaling Safety
- Warm lighting, green/blue colors
- NPCs, shops, save points
- Wider, open spaces feel safer than cramped corridors
- Music shifts to calmer tones

### Signaling Interactivity
- Distinct visual style for interactive objects vs. background
- Slight animation (shimmer, bounce) on pickups and interactables
- Consistent iconography (all doors look alike, all switches share a style)
- Different tile appearance for destructible vs. solid blocks

### Breadcrumbing
Place collectibles or visual hints along the intended path:
- Line of coins leading toward a platform
- Arrows or signs pointing the right direction
- Enemy placement that draws the player forward
- Visible reward at the end of a path (chest, door, NPC)

---

## Common Level Design Patterns by Genre

### Platformer
- **Linear gauntlet**: left-to-right obstacle course with checkpoints
- **Vertical ascent/descent**: climbing or falling with increasing danger
- **Hub and spokes**: central area with branching challenge rooms
- **Auto-scroll**: forced pace with obstacles to dodge
- **Chase sequence**: something pursues the player, forcing forward movement

### Metroidvania
- **Interconnected grid**: rooms on a 2D grid connected by doors/corridors
- **Ability gates**: paths blocked until specific ability is obtained
- **Shortcut loops**: unlocking doors that connect back to earlier areas
- **Warp points**: fast travel between distant regions
- **Dead ends with rewards**: treasure rooms, lore rooms, health upgrades

### RPG / Dungeon
- **Linear with branches**: main corridor with optional side rooms
- **Key and lock**: find keys (literal or metaphorical) to progress
- **Puzzle rooms**: environmental puzzles between combat encounters
- **Circular layout**: paths loop back, reducing backtracking
- **Layered depth**: multiple floors with interconnections

### Roguelike
- **Room-based**: randomly selected rooms connected by corridors
- **Template mixing**: hand-designed room templates combined procedurally
- **Guaranteed path**: ensure a completable critical path exists in every generation
- **Special rooms**: shops, treasure rooms, boss rooms, event rooms
- **Branch difficulty**: off-path rooms are harder but more rewarding

---

## Tiling and Tile-Based Level Construction

### Grid-Based Design
- Sketch levels on graph paper or a grid tool before building in-engine
- One tile = one gameplay unit (one block the player can stand on, one gap to jump)
- Player character size determines minimum hallway width and jump distances

### Measurement in Tiles
Define your metrics based on tile size and character abilities:
```
Player width: 1 tile
Player height: 2 tiles (common for 16x16 tile games)
Min jump height: 3 tiles
Max jump height: 5 tiles
Min jump distance: 3 tiles
Max jump distance: 7 tiles
Min hallway width: 3 tiles
Min ceiling height: 3 tiles
```
Use these metrics to ensure all gaps are jumpable and all passages are passable.

### Layer Organization
```
Layer 0: Background (decorative, non-colliding)
Layer 1: Background details (parallax, distant scenery)
Layer 2: Main terrain (collisions, platforms)
Layer 3: Foreground details (overlapping vines, foreground pillars)
Layer 4: Foreground (closest layer, purely decorative)
```

---

## Godot TileMap Usage for Levels

### TileMapLayer Setup (Godot 4.3+)
Each layer is a separate TileMapLayer node:
```
Level (Node2D)
  +-- BackgroundTiles (TileMapLayer)
  +-- TerrainTiles (TileMapLayer)       # physics enabled
  +-- DecorationTiles (TileMapLayer)
  +-- ForegroundTiles (TileMapLayer)
  +-- Entities (Node2D)                  # spawned enemies, items
```

### TileSet Configuration
- **Physics layer**: add CollisionPolygon2D shapes to solid tiles
- **Navigation layer**: define walkable surfaces for pathfinding
- **Custom data layer**: attach data (e.g., "damage", "slippery") to tiles
- **Terrain sets**: configure auto-tiling rules for seamless terrain painting

### Placing Tiles from Code
```gdscript
# Place a tile
tilemap.set_cell(Vector2i(5, 3), source_id, atlas_coords)

# Erase a tile
tilemap.erase_cell(Vector2i(5, 3))

# Get tile data
var tile_data = tilemap.get_cell_tile_data(Vector2i(5, 3))
if tile_data:
    var custom_value = tile_data.get_custom_data("damage")
```

### Procedural Level Generation with TileMaps
```gdscript
# Simple random room generation
func generate_room(width: int, height: int) -> void:
    for x in range(width):
        for y in range(height):
            if x == 0 or x == width - 1 or y == 0 or y == height - 1:
                terrain_tiles.set_cell(Vector2i(x, y), 0, wall_atlas_coords)
            else:
                terrain_tiles.set_cell(Vector2i(x, y), 0, floor_atlas_coords)
```

---

## Boss Arena Design

### Arena Principles
- **Readable space**: clear boundaries, no visual clutter
- **Appropriate size**: large enough to dodge, small enough to maintain tension
- **Flat or simple terrain**: boss mechanics are the challenge, not the floor
- **No escape**: lock the player in once the fight starts (close doors, raise walls)
- **Health/ammo sources**: if the fight is long, provide ways to sustain

### Arena Layout Types
- **Open rectangle**: classic, works for most bosses. Dodge in any direction.
- **Circular**: good for bosses that move around the perimeter.
- **Multi-platform**: elevated platforms for ranged bosses, verticality adds complexity.
- **Phased arena**: arena changes between boss phases (walls crumble, lava rises, platforms shift).
- **Corridor**: narrow space for chase-style bosses.

### Boss Design Integration
- Arena should complement the boss's attack patterns
- If the boss has wide sweeping attacks, provide cover or elevated positions
- If the boss has ranged attacks, provide obstacles to dodge behind
- Telegraph arena hazards clearly before they activate
- Place the entrance so the player sees the boss before engaging (dramatic reveal)

### Pre-Boss Setup
- Place a save point or checkpoint immediately before the boss room
- Provide a brief rest area (empty room, health pickup) before the encounter
- Visual/audio cues that signal an upcoming boss (ominous door, music shift, environmental change)

---

## Secret Areas and Optional Content

### Why Secrets Matter
- Reward exploration and attentive players
- Add replayability (missed secrets = reason to return)
- Provide shortcuts or powerful items for observant players
- Create community discussion and shared discovery

### Secret Placement Techniques
- **Suspicious wall**: a wall that looks slightly different (crack, discoloration)
- **Hidden passage**: walk through a fake wall (subtle visual hint required)
- **Destructible blocks**: a block type that can be broken, revealing a path
- **Off-screen path**: a platform or tunnel just beyond the visible camera boundary
- **Sequence break reward**: reaching an area "early" through skillful play

### Signaling Secrets (Fair Hints)
- A visible collectible behind a wall suggests a hidden entrance nearby
- A room on the map with no visible entrance
- An NPC or environmental text that hints at the secret
- A unique tile, decoration, or sound near the secret
- A consistent rule: "every room with a cracked wall has a secret"

### Secret Reward Scaling
- Easy-to-find secrets: small currency or consumable rewards
- Moderate secrets: health upgrades, useful equipment
- Hard-to-find secrets: powerful items, lore, cosmetics
- Master secrets: game-changing abilities, alternate endings

### Optional Challenge Rooms
- Clearly optional (branching path, locked door with visible key)
- Higher difficulty than the main path
- Better rewards than mandatory content
- Teach advanced techniques or test mastery
- Can be designed for speedrun or completionist audiences
