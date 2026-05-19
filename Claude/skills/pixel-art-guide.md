# Pixel Art Guide

## Fundamentals

### What Makes Good Pixel Art
- **Intentional placement**: every pixel is deliberately chosen, not approximated
- **Readability**: forms and actions read clearly at intended size
- **Consistency**: uniform pixel density, consistent light source, matching style across all assets
- **Economy**: convey maximum information with minimum pixels
- **Clean lines**: avoid jagged edges, orphan pixels, and double-width outlines unless stylistic

### Pixel Density Rules
- All pixels in a piece should be the same size (no mixing resolutions)
- Avoid sub-pixel rendering or fractional positioning in-game
- Rotation and scaling should snap to whole pixels (or be pre-rendered at target angles)
- Lines should follow consistent stepping patterns (e.g., 1-1-1 or 2-1-2-1, never random)

---

## Color Theory for Pixel Art

### Limited Palettes
Pixel art thrives on constraint. Common palette sizes:
- **4 colors**: Game Boy style, forces strong design decisions
- **8-16 colors**: per-sprite sweet spot for most indie games
- **32 colors**: full scene with good variety
- **Total game palette**: 48-64 colors is common for a cohesive look

### Hue Shifting
The most important pixel art coloring technique. Shift hue as you move between light and shadow:
- **Shadows**: shift hue toward cool (blue/purple)
- **Highlights**: shift hue toward warm (yellow/orange)
- Example: A green object's ramp might go: dark teal > deep green > green > yellow-green > pale yellow
- Avoid simply darkening or lightening the same hue (looks flat and muddy)

### Building Color Ramps
A ramp is a sequence of colors from dark to light for a given material:
1. Start with your mid-tone
2. For shadows: decrease value, increase saturation slightly, shift hue cool
3. For highlights: increase value, decrease saturation slightly, shift hue warm
4. Typical ramp has 3-5 steps
5. Reuse ramp colors across sprites for palette cohesion

### Palette Resources
- Lospec Palette List (lospec.com/palette-list) has hundreds of curated palettes
- Popular palettes: PICO-8 (16 colors), Endesga 32, AAP-64, DB32 (DawnBringer)
- Choose a palette early and stick to it for the entire project

---

## Shading Techniques

### Cel Shading (Hard Edges)
- Two to three levels of shading: shadow, mid-tone, highlight
- Sharp transitions between values (no gradients)
- Most common approach in pixel art
- Reads well at small sizes

### Dithering
Patterns of alternating pixels to create the illusion of a gradient:
- **Checkerboard**: 50% mix, alternating pixels
- **Sparse dither**: 25% or 75% patterns
- Use sparingly; too much dithering creates visual noise
- Best for large areas (skies, backgrounds) or retro aesthetic
- Avoid dithering on small sprites (under 32x32)

### Common Dither Patterns
```
25%:      50%:      75%:
. X . .   X . X .   X . X X
. . . .   . X . X   X X X .
. . . X   X . X .   X X . X
. . . .   . X . X   . X X X
```

### Anti-Aliasing
- **Generally avoid** internal AA in pixel art for small sprites
- **Selective AA**: only on curves and diagonals that need smoothing
- Use intermediate colors at staircase edges to smooth them
- Only AA against the background color if the background is known
- Never auto-AA with software tools; hand-place AA pixels

### Light Source
- Pick ONE global light direction for the entire game (top-left is traditional)
- Maintain this direction on every sprite, tile, and UI element
- Document it and reference it constantly

---

## Character Design at Small Sizes

### Readability
- **Silhouette test**: the character should be identifiable by outline alone
- Exaggerate defining features (large head, oversized weapon, distinctive hair)
- Use high contrast between character and background
- Dark outlines help separate from backgrounds (1px, consistent color)

### Size Guidelines
- **8x8**: iconic, minimal (single-color or 2-3 colors, very abstract)
- **16x16**: classic retro, expressive with constraints (3-4 colors per sprite)
- **24x24**: comfortable detail for characters and enemies
- **32x32**: detailed characters, allows facial expressions
- **48x48 / 64x64**: boss sprites, detailed NPCs, portraits

### Anatomy at Small Scales
- Head: 1/3 to 1/2 of total height (larger than realistic; aids readability)
- Arms: can be 1px wide at 16x16
- Legs: suggest movement with 2-frame walk minimum
- Eyes: single pixel can convey direction; 2x1 or 2x2 for expression
- Outline: consistent 1px dark outline, slightly colored (not pure black)

### Color-Code Characters
- Give each character a unique, recognizable color scheme
- 2-3 dominant colors per character maximum
- The player character should have the highest contrast and most distinct silhouette

---

## Animation Principles

### Frame Counts
- **Idle**: 2-4 frames (subtle breathing or bobbing)
- **Walk**: 4-6 frames (minimum 4 for smooth cycle)
- **Run**: 4-8 frames
- **Attack**: 3-5 frames (anticipation, swing, follow-through)
- **Jump**: 2-3 frames (launch, apex/air, land)
- **Death**: 3-6 frames
- **Hit/Hurt**: 1-2 frames (flash white + knockback sells it)

### Timing
Standard frame durations (at 60 FPS game speed):
- Idle breathing: 8-12 frames per animation frame (slow)
- Walk cycle: 6-8 frames per animation frame
- Run cycle: 4-6 frames per animation frame
- Attack: 2-4 frames per animation frame (fast, snappy)
- Use variable timing: anticipation (slow) > action (fast) > recovery (medium)

### Squash and Stretch
Even at pixel scale, squash/stretch adds life:
- **Jump launch**: squash horizontally (wider, shorter) for 1-2 frames
- **Jump apex**: stretch vertically (taller, thinner)
- **Landing**: squash again, then return to normal
- Keep total pixel volume roughly consistent

### Smear Frames
For fast actions, use 1-2 frames that stretch or blur the sprite:
- Sword swing: elongated blade across the arc
- Dash: stretched body in movement direction
- These frames are only visible for 1-2 game frames but add immense impact

### Animation Principles Summary
1. **Anticipation**: wind up before action
2. **Follow-through**: motion continues past the action point
3. **Ease in/out**: movements start slow, speed up, slow down
4. **Exaggeration**: amplify motion beyond realism for clarity
5. **Secondary motion**: hair, cape, or particles trail behind

---

## Tileset Design

### Tile Sizes
- **8x8**: very retro, NES-style, limited detail
- **16x16**: most common for pixel art games, good balance
- **32x32**: detailed environments, slightly less retro feel
- Stick to ONE tile size per tileset layer

### Seamless Tiling
- Edges must match on all connectable sides
- Draw the interior first, then make edges compatible
- Test by placing tiles in a grid early and often
- Avoid strong patterns that create visible repetition

### Auto-Tile / Terrain System (Godot)
Godot's TileSet terrain system uses bitmask patterns to auto-select the right tile based on neighbors:
- Define terrain types (ground, wall, water)
- Paint terrain peering bits on each tile in the TileSet editor
- Place terrains in the TileMap; Godot picks the correct tile variant
- 3x3 (minimal) mode: 8 neighbors, 47 unique tiles for full coverage
- You can start with fewer tiles and add variants later

### Tileset Organization
```
Essential tiles for a terrain:
- Center (fully surrounded)
- 4 edges (top, bottom, left, right)
- 4 outer corners
- 4 inner corners
- Single tile (isolated)
- Horizontal and vertical corridors
Total for basic set: ~15 minimum, 47 for full 3x3 bitmask
```

### Variation and Detail
- Create 2-3 variants of common tiles (grass, stone) to break repetition
- Add decorative overlay tiles (cracks, moss, debris) on a separate layer
- Animated tiles for water, lava, torches (Godot supports animated tiles in TileSet)

---

## UI Design in Pixel Art Style

### Consistency
- UI pixel scale must match game pixel scale
- Use the same palette as the game
- UI borders/frames: 1-2px lines using the game's outline style

### Readable Text
- Use pixel fonts designed for small sizes (minimum 5px tall for readability)
- Maintain consistent spacing between characters
- Background panels or shadows behind text for contrast
- Test readability at actual game resolution, not zoomed

### Common UI Elements
- **Health bar**: outlined rectangle with fill, 1-2px border
- **Buttons**: 9-slice panels with text centered, hover state = brighten or shift
- **Panels**: 9-slice background with 1-2px border, slightly transparent fill
- **Icons**: match the game's sprite resolution (e.g., 16x16 item icons for a 16x16 game)

---

## Common Mistakes to Avoid

1. **Mixing pixel densities**: different sized pixels in the same scene
2. **Pillow shading**: shading that follows the outline uniformly (like a pillow)
3. **Banding**: parallel lines of shading that follow contours mechanically
4. **Too many colors**: every new color should earn its place
5. **Jagged lines**: inconsistent line stepping patterns
6. **Noise**: random pixel variation that adds no information
7. **Over-dithering**: dithering where solid colors would be cleaner
8. **No outline consistency**: mixing outlined and non-outlined sprites
9. **Pure black outlines**: use dark colored outlines (dark blue, dark purple) for a softer look
10. **Ignoring the grid**: pixels not aligned to the grid, especially after scaling/rotation

---

## Resolution Guide

### Choosing Your Resolution
The game's viewport resolution determines the "pixel art feel":

| Viewport     | Feel              | Good For                         |
|--------------|-------------------|----------------------------------|
| 160x144      | Game Boy          | Tiny, iconic, extreme constraint |
| 256x224      | NES/SNES          | Classic retro                    |
| 320x180      | 16:9 retro        | Modern pixel art (common choice) |
| 384x216      | 16:9 comfortable  | Slightly more room               |
| 480x270      | 16:9 detailed     | Detailed pixel art               |
| 640x360      | 16:9 HD pixel     | Large sprites, detailed scenes   |

Multiply by integer scales for window size: 320x180 x4 = 1280x720 (720p).

### Sprite Sheet Standards
- Power-of-two sheet dimensions preferred (256x256, 512x512, 1024x1024)
- Consistent cell sizes per sheet
- No wasted space; pack efficiently
- 1px transparent padding between frames prevents bleeding
- Export as PNG with transparency
- Name convention: `character_action_WxH.png` (e.g., `player_walk_16x16.png`)

### Animation Sheet Layout
```
Row 0: idle (4 frames)
Row 1: walk (6 frames)
Row 2: run (6 frames)
Row 3: attack (4 frames)
Row 4: jump (3 frames)
Row 5: hurt (2 frames)
Row 6: death (4 frames)
```

Each row is one animation. Frame width and height are consistent. Set `hframes` and `vframes` on Sprite2D accordingly, or use SpriteFrames with AnimatedSprite2D.
