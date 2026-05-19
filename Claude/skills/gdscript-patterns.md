# GDScript Patterns Reference

## Syntax Essentials

### Typed Variables
```gdscript
var health: int = 100
var speed: float = 200.0
var player_name: String = "Hero"
var direction: Vector2 = Vector2.ZERO
var items: Array[String] = []
var stats: Dictionary = {}
```

### Annotations

```gdscript
# Export to inspector
@export var speed: float = 200.0
@export var max_health: int = 100
@export var weapon: Resource
@export_range(0.0, 1.0, 0.05) var friction: float = 0.1
@export_enum("Sword", "Bow", "Staff") var weapon_type: int = 0
@export_file("*.tscn") var next_level: String
@export_group("Movement")          # groups following exports in inspector
@export_subgroup("Ground")         # nested group
@export_category("Stats")          # bold category header

# Reference node after _ready()
@onready var sprite: Sprite2D = $Sprite2D
@onready var anim: AnimationPlayer = $AnimationPlayer
@onready var collision: CollisionShape2D = $CollisionShape2D

# Tool scripts run in the editor
@tool
extends Sprite2D
```

### Lifecycle Callbacks
```gdscript
func _ready() -> void:
    # Called once when node enters the tree
    pass

func _process(delta: float) -> void:
    # Called every visual frame (variable rate)
    pass

func _physics_process(delta: float) -> void:
    # Called every physics tick (fixed rate, default 60/s)
    pass

func _unhandled_input(event: InputEvent) -> void:
    # Called for input not consumed by UI
    pass

func _input(event: InputEvent) -> void:
    # Called for ALL input events
    pass

func _enter_tree() -> void:
    # Called when added to the tree (before _ready)
    pass

func _exit_tree() -> void:
    # Called when removed from the tree
    pass
```

---

## Design Patterns

### State Machine

```gdscript
# state_machine.gd
class_name StateMachine
extends Node

@export var initial_state: State
var current_state: State
var states: Dictionary = {}

func _ready() -> void:
    for child in get_children():
        if child is State:
            states[child.name.to_lower()] = child
            child.transitioned.connect(_on_state_transitioned)
    if initial_state:
        initial_state.enter()
        current_state = initial_state

func _process(delta: float) -> void:
    if current_state:
        current_state.update(delta)

func _physics_process(delta: float) -> void:
    if current_state:
        current_state.physics_update(delta)

func _on_state_transitioned(state: State, new_state_name: String) -> void:
    if state != current_state:
        return
    var new_state = states.get(new_state_name.to_lower())
    if new_state == null:
        return
    current_state.exit()
    new_state.enter()
    current_state = new_state
```

```gdscript
# state.gd
class_name State
extends Node

signal transitioned(state: State, new_state_name: String)

func enter() -> void:
    pass

func exit() -> void:
    pass

func update(_delta: float) -> void:
    pass

func physics_update(_delta: float) -> void:
    pass
```

```gdscript
# idle_state.gd
extends State

@export var player: CharacterBody2D
@export var move_state: State

func enter() -> void:
    player.anim.play("idle")

func physics_update(delta: float) -> void:
    if player.velocity.length() > 0:
        transitioned.emit(self, "Moving")
```

### Observer Pattern (Signals)

```gdscript
# event_bus.gd (Autoload)
extends Node

signal player_damaged(amount: int)
signal enemy_killed(enemy_type: String, position: Vector2)
signal coin_collected(value: int)
signal level_completed()
signal game_over()

# Any script can emit:
# EventBus.player_damaged.emit(10)

# Any script can listen:
# EventBus.player_damaged.connect(_on_player_damaged)
```

### Command Pattern

```gdscript
class_name Command
extends RefCounted

func execute() -> void:
    pass

func undo() -> void:
    pass

# Concrete command
class_name MoveCommand
extends Command

var entity: CharacterBody2D
var direction: Vector2

func _init(p_entity: CharacterBody2D, p_direction: Vector2) -> void:
    entity = p_entity
    direction = p_direction

func execute() -> void:
    entity.position += direction

func undo() -> void:
    entity.position -= direction
```

### Object Pool

```gdscript
class_name ObjectPool
extends Node

@export var scene: PackedScene
@export var pool_size: int = 20

var pool: Array[Node] = []

func _ready() -> void:
    for i in pool_size:
        var instance = scene.instantiate()
        instance.set_process(false)
        instance.hide()
        add_child(instance)
        pool.append(instance)

func get_instance() -> Node:
    for obj in pool:
        if not obj.visible:
            obj.show()
            obj.set_process(true)
            return obj
    # Pool exhausted: grow it
    var instance = scene.instantiate()
    add_child(instance)
    pool.append(instance)
    return instance

func release(instance: Node) -> void:
    instance.set_process(false)
    instance.hide()
```

### Component Pattern

```gdscript
# health_component.gd
class_name HealthComponent
extends Node

signal health_changed(current: int, maximum: int)
signal died

@export var max_health: int = 100
var current_health: int

func _ready() -> void:
    current_health = max_health

func take_damage(amount: int) -> void:
    current_health = max(0, current_health - amount)
    health_changed.emit(current_health, max_health)
    if current_health == 0:
        died.emit()

func heal(amount: int) -> void:
    current_health = min(max_health, current_health + amount)
    health_changed.emit(current_health, max_health)
```

---

## Character Movement Patterns

### Top-Down 8-Directional

```gdscript
extends CharacterBody2D

@export var speed: float = 200.0
@export var acceleration: float = 800.0
@export var friction: float = 1000.0

@onready var sprite: Sprite2D = $Sprite2D
@onready var anim: AnimationPlayer = $AnimationPlayer

func _physics_process(delta: float) -> void:
    var input_dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")

    if input_dir != Vector2.ZERO:
        velocity = velocity.move_toward(input_dir * speed, acceleration * delta)
        update_animation(input_dir)
    else:
        velocity = velocity.move_toward(Vector2.ZERO, friction * delta)
        anim.play("idle")

    move_and_slide()

func update_animation(dir: Vector2) -> void:
    if abs(dir.x) > abs(dir.y):
        anim.play("walk_side")
        sprite.flip_h = dir.x < 0
    elif dir.y < 0:
        anim.play("walk_up")
    else:
        anim.play("walk_down")
```

### Platformer

```gdscript
extends CharacterBody2D

@export var speed: float = 200.0
@export var jump_velocity: float = -350.0
@export var gravity_scale: float = 1.0
@export var coyote_time: float = 0.1
@export var jump_buffer_time: float = 0.1

var coyote_timer: float = 0.0
var jump_buffer_timer: float = 0.0
var was_on_floor: bool = false

func _physics_process(delta: float) -> void:
    # Gravity
    if not is_on_floor():
        velocity.y += get_gravity().y * gravity_scale * delta

    # Coyote time
    if was_on_floor and not is_on_floor() and velocity.y >= 0:
        coyote_timer = coyote_time
    if coyote_timer > 0:
        coyote_timer -= delta
    was_on_floor = is_on_floor()

    # Jump buffer
    if Input.is_action_just_pressed("jump"):
        jump_buffer_timer = jump_buffer_time
    if jump_buffer_timer > 0:
        jump_buffer_timer -= delta

    # Jump execution
    var can_jump := is_on_floor() or coyote_timer > 0
    if jump_buffer_timer > 0 and can_jump:
        velocity.y = jump_velocity
        coyote_timer = 0.0
        jump_buffer_timer = 0.0

    # Variable jump height (release to cut short)
    if Input.is_action_just_released("jump") and velocity.y < 0:
        velocity.y *= 0.5

    # Horizontal movement
    var direction := Input.get_axis("move_left", "move_right")
    if direction:
        velocity.x = direction * speed
    else:
        velocity.x = move_toward(velocity.x, 0, speed)

    move_and_slide()
```

### Knockback

```gdscript
var knockback_velocity: Vector2 = Vector2.ZERO

func apply_knockback(direction: Vector2, force: float) -> void:
    knockback_velocity = direction.normalized() * force

func _physics_process(delta: float) -> void:
    # Apply knockback decay
    knockback_velocity = knockback_velocity.move_toward(Vector2.ZERO, 600.0 * delta)

    # Combine with normal movement
    velocity = movement_velocity + knockback_velocity
    move_and_slide()
```

---

## Collision Handling

### Layer/Mask System
- **Layer**: what the object IS (its identity)
- **Mask**: what the object SCANS FOR (what it collides with)

Common setup:
| Layer | Purpose       |
|-------|---------------|
| 1     | World/Terrain |
| 2     | Player        |
| 3     | Enemies       |
| 4     | Player Hitbox |
| 5     | Enemy Hitbox  |
| 6     | Pickups       |
| 7     | Projectiles   |

### Hitbox/Hurtbox Implementation

```gdscript
# hitbox.gd
class_name Hitbox
extends Area2D

@export var damage: int = 10

# hurtbox.gd
class_name Hurtbox
extends Area2D

signal hit(hitbox: Hitbox)

func _ready() -> void:
    area_entered.connect(_on_area_entered)

func _on_area_entered(area: Area2D) -> void:
    if area is Hitbox:
        hit.emit(area)
```

### One-Way Platforms
On the StaticBody2D or TileMap collision:
- Enable `one_way_collision` on the CollisionShape2D
- Player can jump through from below, land on top

---

## Save/Load System

```gdscript
# save_manager.gd (Autoload)
extends Node

const SAVE_PATH := "user://savegame.json"

func save_game(data: Dictionary) -> void:
    var file := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
    if file == null:
        push_error("Cannot open save file: %s" % FileAccess.get_open_error())
        return
    file.store_string(JSON.stringify(data, "\t"))

func load_game() -> Dictionary:
    if not FileAccess.file_exists(SAVE_PATH):
        return {}
    var file := FileAccess.open(SAVE_PATH, FileAccess.READ)
    if file == null:
        return {}
    var json := JSON.new()
    var error := json.parse(file.get_as_text())
    if error != OK:
        push_error("JSON parse error: %s" % json.get_error_message())
        return {}
    return json.data

func delete_save() -> void:
    if FileAccess.file_exists(SAVE_PATH):
        DirAccess.remove_absolute(SAVE_PATH)

func has_save() -> bool:
    return FileAccess.file_exists(SAVE_PATH)
```

Usage:
```gdscript
# Saving
var save_data := {
    "player": {
        "position": {"x": player.position.x, "y": player.position.y},
        "health": player.health,
        "inventory": player.inventory,
    },
    "level": current_level,
    "score": score,
}
SaveManager.save_game(save_data)

# Loading
var data := SaveManager.load_game()
if data.has("player"):
    player.position = Vector2(data.player.position.x, data.player.position.y)
```

---

## Scene Management

### Changing Scenes

```gdscript
# Simple change
get_tree().change_scene_to_file("res://scenes/levels/level_02.tscn")

# With preloading
var next_scene := preload("res://scenes/levels/level_02.tscn")
get_tree().change_scene_to_packed(next_scene)
```

### Scene Transition Manager (Autoload)

```gdscript
# scene_manager.gd
extends CanvasLayer

@onready var anim: AnimationPlayer = $AnimationPlayer
var target_scene: String

func change_scene(path: String) -> void:
    target_scene = path
    anim.play("fade_out")

func _on_animation_finished(anim_name: String) -> void:
    if anim_name == "fade_out":
        get_tree().change_scene_to_file(target_scene)
        anim.play("fade_in")
```

### Passing Data Between Scenes
```gdscript
# Option 1: Autoload global
GameManager.next_level_data = {"spawn_point": "entrance_b"}

# Option 2: Set properties after instantiation
var scene := preload("res://scenes/levels/level_02.tscn").instantiate()
scene.player_start_position = Vector2(100, 200)
get_tree().root.add_child(scene)
get_tree().current_scene.queue_free()
get_tree().current_scene = scene
```

---

## Coroutines with Await

```gdscript
# Wait for a timer
func flash_sprite() -> void:
    sprite.modulate = Color.RED
    await get_tree().create_timer(0.1).timeout
    sprite.modulate = Color.WHITE

# Wait for a signal
func play_cutscene() -> void:
    anim.play("cutscene_intro")
    await anim.animation_finished
    anim.play("cutscene_dialog")
    await anim.animation_finished
    start_gameplay()

# Wait for a custom signal
func spawn_boss() -> void:
    var boss = boss_scene.instantiate()
    add_child(boss)
    boss.play_intro()
    await boss.intro_finished
    boss.start_fight()

# Async loading
func load_level_async(path: String) -> void:
    ResourceLoader.load_threaded_request(path)
    while true:
        var status = ResourceLoader.load_threaded_get_status(path)
        if status == ResourceLoader.THREAD_LOAD_LOADED:
            break
        await get_tree().process_frame
    var scene = ResourceLoader.load_threaded_get(path)
    get_tree().change_scene_to_packed(scene)
```

---

## Custom Resources

```gdscript
# weapon_data.gd
class_name WeaponData
extends Resource

@export var name: String = ""
@export var damage: int = 10
@export var attack_speed: float = 1.0
@export var range_pixels: float = 32.0
@export var icon: Texture2D
@export var projectile_scene: PackedScene
```

Create instances in the editor: right-click in FileSystem > New Resource > WeaponData.
Save as `.tres` files. Reference in scripts with `@export var weapon: WeaponData`.

```gdscript
# enemy_data.gd
class_name EnemyData
extends Resource

@export var display_name: String
@export var max_health: int = 50
@export var speed: float = 80.0
@export var damage: int = 10
@export var xp_reward: int = 5
@export var drop_table: Array[DropEntry] = []
```

---

## Animation from Code

### AnimationPlayer Control

```gdscript
@onready var anim: AnimationPlayer = $AnimationPlayer

func update_animation() -> void:
    if velocity.length() > 0:
        anim.play("walk")
    else:
        anim.play("idle")

# Blend between animations
anim.set_blend_time("idle", "walk", 0.1)
```

### Tweens

```gdscript
# Tween a property
func bounce() -> void:
    var tween := create_tween()
    tween.tween_property(sprite, "scale", Vector2(1.2, 0.8), 0.1)
    tween.tween_property(sprite, "scale", Vector2(0.9, 1.1), 0.1)
    tween.tween_property(sprite, "scale", Vector2.ONE, 0.1)

# Chaining and easing
func float_up_and_fade() -> void:
    var tween := create_tween().set_parallel(true)
    tween.tween_property(self, "position:y", position.y - 30, 0.5).set_ease(Tween.EASE_OUT)
    tween.tween_property(self, "modulate:a", 0.0, 0.5).set_ease(Tween.EASE_IN)
    tween.chain().tween_callback(queue_free)  # runs after parallel group

# Looping
func pulse() -> void:
    var tween := create_tween().set_loops()
    tween.tween_property(sprite, "modulate", Color(1, 1, 1, 0.5), 0.5)
    tween.tween_property(sprite, "modulate", Color.WHITE, 0.5)

# Easing types: EASE_IN, EASE_OUT, EASE_IN_OUT
# Transition types: TRANS_LINEAR, TRANS_SINE, TRANS_BOUNCE, TRANS_ELASTIC, TRANS_BACK
```

---

## Best Practices and Anti-Patterns

### Do
- Use typed variables everywhere for safety and autocompletion
- Use `@onready` for node references instead of `get_node()` in `_process()`
- Use `_physics_process()` for movement, `_process()` for visuals
- Multiply by `delta` for framerate independence
- Use signals for communication between decoupled systems
- Use `queue_free()` instead of `free()` (deferred is safer)
- Use `is_instance_valid(node)` before accessing potentially freed nodes
- Preload scenes and resources at the top of scripts
- Use StringName or constants for animation names and input actions

### Do Not
- Do not use `$NodePath` in `_process()` (cache with `@onready`)
- Do not store references to freed nodes without validity checks
- Do not use `_process()` for physics calculations
- Do not put game logic in `_draw()` or `_notification()`
- Do not use `call_deferred()` when a signal would be cleaner
- Do not deeply nest nodes when composition is an option
- Do not put all code in one massive script; break into components
- Do not use strings for state comparisons; use enums
- Do not connect signals in `_process()` (connect once in `_ready()`)

### Enums for State

```gdscript
# Good
enum State { IDLE, RUN, JUMP, FALL, ATTACK }
var current_state: State = State.IDLE

# Bad
var current_state: String = "idle"
if current_state == "idel":  # typo, no error
    pass
```
