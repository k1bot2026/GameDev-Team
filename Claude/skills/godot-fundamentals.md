# Godot 4.x Fundamentals Reference

## Architecture Overview

### Node System
Everything in Godot is a **Node**. Nodes are the atomic building blocks:
- Each node has a name, properties, and callbacks (`_ready()`, `_process()`, `_physics_process()`)
- Nodes form parent-child hierarchies
- Children inherit transform from parents
- Nodes are added to the **SceneTree** at runtime

### Scenes
A **Scene** is a reusable branch of nodes saved as a `.tscn` (text) or `.scn` (binary) file:
- Any node subtree can be saved as a scene
- Scenes are instantiated (not "cloned") at runtime
- Scenes can contain other scenes (composition)
- The root scene is set in Project Settings > Application > Run > Main Scene

### SceneTree
The **SceneTree** is the runtime container managing all active nodes:
- `get_tree()` accesses it from any node
- Provides `process` and `physics_process` loops
- Manages groups, pause state, and scene changing
- `get_tree().change_scene_to_file("res://path.tscn")` switches scenes
- `get_tree().change_scene_to_packed(packed_scene)` for preloaded scenes

---

## Essential Node Types for 2D Games

### Node2D
Base for all 2D nodes. Provides `position`, `rotation`, `scale`, `z_index`. Use as an organizational parent or custom logic container.

### Sprite2D
Displays a texture. Key properties:
- `texture`: the image resource
- `hframes` / `vframes`: split a sprite sheet into frames
- `frame`: current frame index
- `flip_h` / `flip_v`: mirror the sprite
- `offset`: shift the texture without moving the node

### CharacterBody2D
Physics body for player/NPC movement. Handles collisions without being pushed by physics:
- `move_and_slide()` is the primary movement method
- `velocity` property drives movement
- `is_on_floor()`, `is_on_wall()`, `is_on_ceiling()` for collision state
- Requires a `CollisionShape2D` child
- `up_direction` defines what counts as "floor" (default `Vector2.UP`)

### RigidBody2D
Physics-simulated body. Reacts to forces and gravity:
- Use for objects that should tumble, bounce, fall naturally
- `apply_force()`, `apply_impulse()`, `apply_central_impulse()`
- Avoid directly setting `position`; use forces instead
- Requires a `CollisionShape2D` child

### StaticBody2D
Immovable collision body for walls, floors, platforms:
- Zero performance cost for physics
- Requires a `CollisionShape2D` child

### Area2D
Detection zone, not a solid body:
- Emits `body_entered`, `body_exited`, `area_entered`, `area_exited` signals
- Use for: pickups, damage zones, triggers, detection ranges
- Requires a `CollisionShape2D` child
- Can override gravity and damping in its region

### CollisionShape2D
Defines collision geometry. Always a child of a physics body or Area2D:
- `shape` property: RectangleShape2D, CircleShape2D, CapsuleShape2D, SegmentShape2D, ConvexPolygonShape2D
- Keep shapes simple for performance
- One body can have multiple collision shapes

### TileMapLayer (Godot 4.3+)
Tile-based map rendering. Replaces the old TileMap node:
- Each layer is a separate node (ground, walls, decorations)
- Uses a `TileSet` resource
- Supports physics layers, navigation layers, custom data layers
- Auto-tiling with terrain system
- `set_cell(coords, source_id, atlas_coords)` to place tiles from code

### Camera2D
Viewport camera for 2D:
- `position_smoothing_enabled` for smooth follow
- `limit_left/right/top/bottom` to constrain camera
- `zoom` property (Vector2)
- `drag_horizontal_enabled` / `drag_vertical_enabled` for deadzone
- Only one Camera2D can be `current` at a time
- `make_current()` to switch cameras

### AnimationPlayer
Keyframe animation of any property on any node:
- Can animate properties, call methods, emit signals
- `play("animation_name")` / `stop()` / `queue("name")`
- `animation_finished` signal for chaining
- Autoplay setting for startup animations
- Blend times for transitions between animations

### AnimatedSprite2D
Simpler sprite animation (frame-by-frame):
- Uses a `SpriteFrames` resource
- `play("animation_name")` / `stop()`
- `animation_finished` signal
- `speed_scale` to adjust playback speed
- Good for simple character animations

### AudioStreamPlayer2D
Positional audio in 2D space:
- Sound attenuates with distance from the listener (Camera2D)
- `max_distance` controls audible range
- `play()` / `stop()`
- `finished` signal
- `attenuation` curve type

### CanvasLayer
Renders children on a separate layer, ignoring camera transform:
- `layer` property: higher values draw on top
- Essential for HUD, UI overlays, parallax backgrounds
- Children use their own coordinate system

### Control Nodes (UI)
Base class for all UI elements:
- `Control` > `Button`, `Label`, `TextureRect`, `NinePatchRect`, `Panel`
- Layout containers: `VBoxContainer`, `HBoxContainer`, `GridContainer`, `MarginContainer`, `CenterContainer`
- Anchors and margins for responsive positioning
- Theme system for consistent styling
- Focus system for keyboard/gamepad navigation

### Timer
Emits `timeout` signal after a set duration:
- `wait_time`: seconds
- `one_shot`: fire once or repeat
- `autostart`: begin on `_ready()`
- `start()` / `stop()`
- Use `get_tree().create_timer(seconds)` for one-off inline timers

---

## Scene Composition Patterns

### Composition Over Inheritance
Prefer building entities by combining child nodes rather than deep inheritance:
```
Player (CharacterBody2D)
  +-- Sprite2D
  +-- CollisionShape2D
  +-- AnimationPlayer
  +-- HurtboxArea (Area2D)
  |     +-- CollisionShape2D
  +-- HitboxArea (Area2D)
  |     +-- CollisionShape2D
  +-- Camera2D
  +-- StateMachine (Node)
```

### Hitbox/Hurtbox Pattern
- **Hitbox**: Area2D on the attacker, deals damage
- **Hurtbox**: Area2D on the target, receives damage
- Use collision layers to control what hits what (e.g., player hitbox on layer 2, enemy hurtbox mask includes layer 2)

### Component Pattern
Attach reusable behavior nodes:
```
Enemy (CharacterBody2D)
  +-- HealthComponent (Node)
  +-- DamageComponent (Node)
  +-- DropTableComponent (Node)
  +-- PathfindingComponent (Node)
```

### Packed Scene Instantiation
```gdscript
var bullet_scene = preload("res://scenes/bullet.tscn")

func shoot():
    var bullet = bullet_scene.instantiate()
    bullet.global_position = muzzle.global_position
    bullet.direction = Vector2.RIGHT.rotated(rotation)
    get_tree().current_scene.add_child(bullet)
```

---

## Project Structure Best Practices

```
project/
  project.godot
  export_presets.cfg
  assets/
    sprites/
      player/
      enemies/
      tiles/
      ui/
    audio/
      sfx/
      music/
    fonts/
  scenes/
    player/
      player.tscn
      player.gd
    enemies/
      slime.tscn
      slime.gd
    levels/
      level_01.tscn
      level_02.tscn
    ui/
      hud.tscn
      main_menu.tscn
      pause_menu.tscn
  scripts/
    autoload/
      game_manager.gd
      audio_manager.gd
      scene_manager.gd
    resources/
      weapon_data.gd
      enemy_data.gd
    components/
      health_component.gd
      hitbox_component.gd
  resources/
    weapons/
      sword.tres
    enemies/
      slime_data.tres
  addons/
```

Key rules:
- Keep `.tscn` and its `.gd` script together
- Group by feature, not by file type
- Use `autoload/` for global managers
- Use `resources/` for data-driven game content

---

## Command Line Usage

```bash
# Run the project
godot --path /path/to/project

# Run a specific scene
godot --path /path/to/project res://scenes/levels/level_01.tscn

# Export (headless, for CI/CD)
godot --headless --path /path/to/project --export-release "Linux/X11" build/game.x86_64
godot --headless --path /path/to/project --export-release "Windows Desktop" build/game.exe
godot --headless --path /path/to/project --export-release "macOS" build/game.dmg
godot --headless --path /path/to/project --export-release "Web" build/index.html

# Run with debug flags
godot --path /path/to/project --debug
godot --path /path/to/project --verbose

# Editor
godot --path /path/to/project --editor
```

---

## Resource System

### Text Resources (.tres)
Human-readable resource files. Editable in text editors:
```
[gd_resource type="Resource" script_class="WeaponData" load_steps=2 format=3]
[ext_resource type="Script" path="res://scripts/resources/weapon_data.gd" id="1"]
[resource]
script = ExtResource("1")
damage = 10
attack_speed = 1.5
```

### Binary Resources (.res)
Binary format. Smaller, faster to load. Not version-control friendly.

### When to use which
- `.tres` for game data, configuration, small resources (version control friendly)
- `.res` for large data or when load speed matters
- Imported assets (images, audio) become `.import` files automatically

---

## Import System

When you add assets to the project folder, Godot auto-imports them:
- Creates `.import` files alongside originals
- Stores processed data in `.godot/imported/`
- `.import` files should be committed to version control
- `.godot/` directory should be gitignored

### Re-importing
Change import settings in the Import dock in the editor, or edit `.import` files directly.

---

## Pixel Art Settings

### Project Settings
```
# Rendering
rendering/textures/canvas_textures/default_texture_filter = "Nearest"
rendering/renderer/rendering_method = "gl_compatibility"  # best for 2D

# Display
display/window/size/viewport_width = 320    # game resolution
display/window/size/viewport_height = 180
display/window/size/window_width_override = 1280   # window size
display/window/size/window_height_override = 720
display/window/stretch/mode = "viewport"    # or "canvas_items"
display/window/stretch/aspect = "keep"

# For crisp pixels
rendering/2d/snap/snap_2d_transforms_to_pixel = true
rendering/2d/snap/snap_2d_vertices_to_pixel = true
```

### Per-Texture Settings
In the Import dock:
- Filter: `Nearest` (no interpolation)
- Repeat: Off (unless tiling)
- Compress: Lossless (PNG)

### Camera2D for Pixel Art
- Disable `position_smoothing` or use pixel-snapped smoothing
- Set `zoom` to integer values for sharpest pixels

---

## Signal System

### Connecting Signals

In the editor: Node dock > Signals tab > double-click to connect.

In code:
```gdscript
# Connect
button.pressed.connect(_on_button_pressed)
enemy.health_depleted.connect(_on_enemy_died)

# Connect with arguments via Callable.bind()
button.pressed.connect(_on_button_pressed.bind(item_id))

# One-shot connection (auto-disconnects after first emit)
timer.timeout.connect(_on_timeout, CONNECT_ONE_SHOT)

# Disconnect
button.pressed.disconnect(_on_button_pressed)
```

### Custom Signals
```gdscript
signal health_changed(new_health: int)
signal died

func take_damage(amount: int) -> void:
    health -= amount
    health_changed.emit(health)
    if health <= 0:
        died.emit()
```

---

## Input Map Configuration

Define actions in Project Settings > Input Map:

```gdscript
# Checking input
func _physics_process(delta: float) -> void:
    var direction := Input.get_vector("move_left", "move_right", "move_up", "move_down")
    velocity = direction * speed
    move_and_slide()

func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("jump"):
        jump()
    if event.is_action_pressed("attack"):
        attack()
```

Common actions to define:
- `move_left`, `move_right`, `move_up`, `move_down`
- `jump`, `attack`, `interact`, `dash`
- `pause`, `menu`
- Map to keyboard AND gamepad for dual support

---

## Autoload / Singleton Pattern

Register in Project Settings > Autoload:

```gdscript
# scripts/autoload/game_manager.gd
extends Node

var score: int = 0
var current_level: int = 1
var player_health: int = 100

signal score_changed(new_score: int)

func add_score(points: int) -> void:
    score += points
    score_changed.emit(score)

func reset() -> void:
    score = 0
    current_level = 1
    player_health = 100
```

Access from anywhere:
```gdscript
GameManager.add_score(100)
GameManager.score_changed.connect(_on_score_changed)
```

Common autoloads:
- **GameManager**: game state, score, progression
- **AudioManager**: play SFX/music globally, manage audio buses
- **SceneManager**: scene transitions with fade effects
- **SaveManager**: save/load game data
- **EventBus**: global signal hub for decoupled communication
