# Game UI Design Reference

## UI Categories

### HUD (Heads-Up Display)
Persistent on-screen information during gameplay:
- Health bar / hearts
- Score / currency
- Minimap
- Ammo / resource counters
- Ability cooldowns
- Status effects

Design rules:
- Minimize HUD elements; show only what the player needs constantly
- Place in screen corners to avoid obscuring gameplay
- Consider hiding/fading HUD when not relevant
- Keep HUD at the same pixel resolution as the game

### Menus
Screens that pause or overlay gameplay:
- Main menu (new game, continue, settings, quit)
- Pause menu (resume, settings, quit to menu)
- Settings (audio, video, controls, accessibility)
- Game over / victory screen

### Dialog / Text
In-game communication:
- NPC dialog boxes
- Item descriptions
- Tutorial prompts
- Narrative text / cutscene captions

### Inventory
Item management interface:
- Grid-based (Resident Evil, Minecraft)
- List-based (classic RPGs)
- Equipment slots (paper doll)
- Quick-access toolbar

---

## Pixel Art UI Design Patterns

### Visual Consistency
- UI pixels must match game pixels (no mixing resolutions)
- Use the game's color palette for all UI elements
- Outline style should match sprites (1px dark colored outlines)
- Keep the same light source direction as the game sprites

### Panel Design
```
Typical pixel art panel:
+------------------+
|##################|   <- 1px border (dark color)
|# +------------+ #|   <- 1px inner highlight (lighter)
|# |            | #|   <- Fill (dark, semi-transparent, or themed)
|# |  Content   | #|
|# |            | #|
|# +------------+ #|
|##################|
+------------------+
```

### Button States
- **Normal**: base panel color
- **Hover/Focus**: brighten by 1-2 palette steps, or add highlight border
- **Pressed**: darken by 1-2 palette steps, offset content 1px down
- **Disabled**: desaturated, reduced contrast

### Icon Design
- Match the game's sprite size (16x16, 24x24, 32x32)
- Clear silhouette even at small size
- Distinct shapes for different item categories
- Consistent border/outline treatment

---

## NinePatchRect (9-Slice Scaling)

NinePatchRect divides a texture into 9 regions for scalable UI elements:
```
+---+-------+---+
| 1 |   2   | 3 |   Corners (1,3,7,9): never scaled
+---+-------+---+   Edges (2,8): stretch horizontally
|   |       |   |   Edges (4,6): stretch vertically
| 4 |   5   | 6 |   Center (5): stretches both ways
|   |       |   |
+---+-------+---+
| 7 |   8   | 9 |
+---+-------+---+
```

### Godot NinePatchRect Setup
```
NinePatchRect node:
  texture = your_panel_texture.png
  patch_margin_left = 4      # width of left column in pixels
  patch_margin_top = 4       # height of top row in pixels
  patch_margin_right = 4     # width of right column
  patch_margin_bottom = 4    # height of bottom row
  axis_stretch_horizontal = "Tile"  # or "Stretch"
  axis_stretch_vertical = "Tile"    # or "Stretch"
```

Use "Tile" for pixel art to preserve pixel density. Use "Stretch" for smooth/painted art.

### Creating 9-Slice Textures
- Design a small panel (e.g., 16x16 or 24x24)
- Ensure the corners are at least 3-4px
- The center and edges should tile cleanly
- Export at 1x pixel scale; Godot handles the rest

---

## Godot Control Nodes Overview

### Layout Containers

**VBoxContainer**: stacks children vertically
```
[ Child A ]
[ Child B ]
[ Child C ]
```

**HBoxContainer**: stacks children horizontally
```
[ Child A ] [ Child B ] [ Child C ]
```

**GridContainer**: arranges in a grid
- `columns` property sets the number of columns
- Children fill left-to-right, top-to-bottom

**MarginContainer**: adds padding around a single child
- Set margins via theme overrides or properties

**CenterContainer**: centers its child within its bounds

**PanelContainer**: draws a StyleBox background behind its child

**ScrollContainer**: adds scrollbar for overflowing content
- Useful for inventory lists, settings pages, long text

**AspectRatioContainer**: maintains child aspect ratio

### Sizing System
- **Minimum size**: the smallest a Control can be (`custom_minimum_size`)
- **Size flags**: how a Control fills available space in a container
  - `SIZE_FILL`: expand to fill available space
  - `SIZE_EXPAND`: request more space from the container
  - `SIZE_SHRINK_BEGIN/CENTER/END`: align within allocated space
- **Anchors**: pin edges to parent (0.0 = left/top, 1.0 = right/bottom)
- **Grow direction**: which way the node expands from its anchor

### Common UI Node Tree
```
CanvasLayer (layer 10, above game)
  +-- Control (full rect, anchors 0-1 on all sides)
       +-- MarginContainer
            +-- VBoxContainer
                 +-- HBoxContainer (top bar)
                 |    +-- HealthBar
                 |    +-- ScoreLabel
                 +-- Spacer (Control, expand vertical)
                 +-- HBoxContainer (bottom bar)
                      +-- InventoryBar
```

---

## Health Bar Implementations

### Simple TextureProgressBar
```
TextureProgressBar:
  texture_under = health_bar_empty.png
  texture_progress = health_bar_full.png
  value = 100  # percentage
  fill_mode = 0  # left to right
```

### Segmented Hearts (Zelda-style)
```gdscript
# hearts_container.gd
extends HBoxContainer

@export var heart_full: Texture2D
@export var heart_half: Texture2D
@export var heart_empty: Texture2D
@export var max_hearts: int = 5

var hearts: Array[TextureRect] = []

func _ready() -> void:
    for i in max_hearts:
        var heart := TextureRect.new()
        heart.texture = heart_full
        heart.stretch_mode = TextureRect.STRETCH_KEEP
        add_child(heart)
        hearts.append(heart)

func update_hearts(current_hp: int, max_hp: int) -> void:
    var hp_per_heart := max_hp / max_hearts
    for i in max_hearts:
        var heart_hp := current_hp - (i * hp_per_heart)
        if heart_hp >= hp_per_heart:
            hearts[i].texture = heart_full
        elif heart_hp > 0:
            hearts[i].texture = heart_half
        else:
            hearts[i].texture = heart_empty
```

### Animated Health Bar
```gdscript
# Smooth health bar with damage delay
@onready var health_bar: ProgressBar = $HealthBar
@onready var damage_bar: ProgressBar = $DamageBar  # behind health bar, different color

func update_health(new_health: int) -> void:
    health_bar.value = new_health
    # Damage bar drains slowly to show recent damage
    var tween := create_tween()
    tween.tween_property(damage_bar, "value", new_health, 0.5).set_delay(0.3)
```

### Boss Health Bar
- Full screen width at top or bottom
- Show boss name above the bar
- Phase indicators (notches at 50%, 25%)
- Animate fill on boss intro (zero to full, dramatic)

---

## Menu Navigation Patterns

### Focus-Based Navigation (Gamepad/Keyboard)
```gdscript
# menu.gd
extends Control

@onready var buttons: Array[Button] = [
    $PlayButton, $SettingsButton, $QuitButton
]

func _ready() -> void:
    # Set focus neighbors for manual control or let Godot auto-navigate
    buttons[0].grab_focus()
    for button in buttons:
        button.focus_entered.connect(_on_button_focused.bind(button))

func _on_button_focused(button: Button) -> void:
    # Visual feedback for focused button
    pass
```

### Menu Stack Pattern
```gdscript
# menu_manager.gd
var menu_stack: Array[Control] = []

func push_menu(menu: Control) -> void:
    if menu_stack.size() > 0:
        menu_stack.back().hide()
    menu_stack.append(menu)
    menu.show()

func pop_menu() -> void:
    if menu_stack.size() > 0:
        menu_stack.pop_back().hide()
    if menu_stack.size() > 0:
        menu_stack.back().show()

func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("ui_cancel"):
        if menu_stack.size() > 1:
            pop_menu()
```

### Button Layout
- Vertical list for main menus (most common, gamepad-friendly)
- Grid for inventory / item selection
- Horizontal tabs for settings categories
- Always have a back/cancel option visible
- Highlight the default/recommended option

---

## Dialog System Design

### Simple Dialog Box
```
+------------------------------------------+
| [Portrait]  Character Name               |
|                                           |
|  Dialog text appears here, one letter     |
|  at a time for typewriter effect...       |
|                                    [Next] |
+------------------------------------------+
```

### Dialog System Architecture
```gdscript
# dialog_box.gd
extends CanvasLayer

@onready var name_label: Label = $Panel/NameLabel
@onready var text_label: RichTextLabel = $Panel/TextLabel
@onready var portrait: TextureRect = $Panel/Portrait

var dialog_lines: Array[Dictionary] = []
var current_line: int = 0
var is_typing: bool = false

signal dialog_finished

func start_dialog(lines: Array[Dictionary]) -> void:
    dialog_lines = lines
    current_line = 0
    show()
    display_line()

func display_line() -> void:
    var line = dialog_lines[current_line]
    name_label.text = line.get("name", "")
    portrait.texture = line.get("portrait", null)
    text_label.text = line.get("text", "")
    text_label.visible_ratio = 0.0
    is_typing = true
    var tween := create_tween()
    tween.tween_property(text_label, "visible_ratio", 1.0,
        line.text.length() * 0.03)  # 0.03s per character
    tween.finished.connect(func(): is_typing = false)

func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("interact"):
        if is_typing:
            text_label.visible_ratio = 1.0
            is_typing = false
        else:
            current_line += 1
            if current_line >= dialog_lines.size():
                hide()
                dialog_finished.emit()
            else:
                display_line()
```

### Dialog Data Format
```json
[
    {"name": "Elder", "text": "The forest grows dark...", "portrait": "elder_worried"},
    {"name": "Player", "text": "What happened here?", "portrait": "player_neutral"},
    {"name": "Elder", "text": "The ancient seal has weakened.", "portrait": "elder_sad"}
]
```

### Dialog Choices
```gdscript
# For branching dialog, add a "choices" key:
# {"text": "Will you help?", "choices": ["Yes", "No", "Tell me more"]}
# Display as vertical buttons; each leads to a different dialog branch
```

---

## Inventory UI Patterns

### Grid Inventory
```
+--+--+--+--+--+
|  |  |  |  |  |   5 columns x 4 rows = 20 slots
+--+--+--+--+--+   Each slot: icon + quantity badge
|  |  |  |  |  |   Hover: show item tooltip
+--+--+--+--+--+   Click: select/use/equip
|  |  |  |  |  |   Drag: move between slots
+--+--+--+--+--+
|  |  |  |  |  |
+--+--+--+--+--+
```

### Slot Implementation
```gdscript
# inventory_slot.gd
extends Panel

@onready var icon: TextureRect = $Icon
@onready var quantity_label: Label = $QuantityLabel

var item_data: Resource = null

func set_item(data: Resource, count: int = 1) -> void:
    item_data = data
    if data:
        icon.texture = data.icon
        icon.show()
        quantity_label.text = str(count) if count > 1 else ""
        quantity_label.visible = count > 1
    else:
        icon.hide()
        quantity_label.hide()
```

### Tooltip Pattern
```gdscript
# Show tooltip on hover, positioned near the cursor
func _on_slot_mouse_entered(slot: Control) -> void:
    if slot.item_data:
        tooltip.set_item(slot.item_data)
        tooltip.global_position = slot.global_position + Vector2(slot.size.x + 4, 0)
        tooltip.show()
```

### Equipment / Paper Doll
- Central character preview
- Equipment slots arranged around the character (head, body, weapon, accessory)
- Stat comparison when hovering a new item over an equipped slot
- Visual feedback on the character preview when equipment changes

---

## Responsive UI for Different Resolutions

### Stretch Modes (Project Settings)
- `viewport`: render at game resolution, scale the entire viewport (best for pixel art)
- `canvas_items`: UI elements scale, game renders at native resolution
- Use `viewport` for pixel-perfect games; all UI is at game resolution

### Anchor Presets
Pin UI elements to screen edges regardless of window size:
```
Top-left: anchors (0, 0, 0, 0)     Top-right: anchors (1, 0, 1, 0)
Bottom-left: anchors (0, 1, 0, 1)  Bottom-right: anchors (1, 1, 1, 1)
Full rect: anchors (0, 0, 1, 1)    Center: anchors (0.5, 0.5, 0.5, 0.5)
Top-wide: anchors (0, 0, 1, 0)     Bottom-wide: anchors (0, 1, 1, 1)
```

### Safe Margins
Account for different aspect ratios:
- 16:9 is standard, but support 16:10, 21:9, 4:3
- Keep critical UI within the center 90% of the screen
- Use `MarginContainer` with percentage-based margins
- Test at multiple resolutions

---

## Theme and StyleBox in Godot

### Theme Resource
A Theme defines the visual style for all Control nodes:
```gdscript
# Create or load a theme
var theme := Theme.new()

# Set for a specific control type
theme.set_color("font_color", "Label", Color.WHITE)
theme.set_font_size("font_size", "Label", 8)
theme.set_stylebox("normal", "Button", my_stylebox)
theme.set_stylebox("hover", "Button", my_hover_stylebox)
theme.set_stylebox("pressed", "Button", my_pressed_stylebox)
```

Apply a theme to a root Control node; all children inherit it.

### StyleBox Types

**StyleBoxFlat**: solid color with optional border, corner radius, shadow
```
StyleBoxFlat:
  bg_color = Color(0.1, 0.1, 0.2, 0.9)
  border_width_left/right/top/bottom = 2
  border_color = Color(0.5, 0.5, 0.7)
  corner_radius = 0  # keep 0 for pixel art
```

**StyleBoxTexture**: uses a texture, supports 9-slice margins
```
StyleBoxTexture:
  texture = panel_texture.png
  margin_left/right/top/bottom = 4  # 9-slice margins
  axis_stretch_horizontal = AXIS_STRETCH_MODE_TILE
```

**StyleBoxEmpty**: invisible, use for hiding default backgrounds

### Pixel Art Theme Tips
- Set all corner radii to 0
- Use `StyleBoxTexture` with tiled 9-slice for panels
- Set font to a pixel font (.ttf or .fnt)
- Font size should match your pixel scale
- Disable font antialiasing in import settings
- Set `border_width` to multiples of your pixel size

---

## Accessibility Considerations

### Visual Accessibility
- **Color blindness**: do not rely on color alone; use shapes, patterns, and labels
- **High contrast mode**: option to increase contrast between UI and background
- **Scalable text**: allow font size adjustment
- **Icon + text**: pair icons with text labels where possible
- **Screen reader support**: set `tooltip_text` and accessibility descriptions on controls

### Input Accessibility
- **Rebindable controls**: always allow key remapping
- **Multiple input methods**: support keyboard, mouse, and gamepad simultaneously
- **Hold vs. toggle**: offer toggle option for held inputs (sprint, aim)
- **Input assist**: optional aim assist, longer timing windows
- **One-handed mode**: consider layouts that work with reduced inputs

### Gameplay Accessibility
- **Difficulty options**: easy/normal/hard, or granular sliders (damage, speed, timing)
- **Skip options**: ability to skip difficult sections or cutscenes
- **Visual cues for audio**: screen flash or icon for important sounds
- **Subtitles**: always for dialog, optionally for sound effects
- **Pause anywhere**: never lock the player out of pausing

### Godot Accessibility Implementation
```gdscript
# Set accessibility text
button.tooltip_text = "Start a new game"
button.access_name = "New Game Button"  # for screen readers (if available)

# Ensure keyboard navigation works
button.focus_mode = Control.FOCUS_ALL
# Set focus neighbors explicitly if auto-navigation fails
button.focus_neighbor_bottom = next_button.get_path()
```
