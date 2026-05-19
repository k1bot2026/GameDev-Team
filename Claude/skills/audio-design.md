# Audio Design Reference

## Audio for Indie / Pixel Art Games

### Audio Aesthetic Spectrum
Choose a consistent audio style that matches the visual aesthetic:

| Visual Style       | Audio Style                    |
|--------------------|--------------------------------|
| 1-bit / Game Boy   | Pure chiptune (square, noise)  |
| NES pixel art      | 8-bit chiptune (4 channels)    |
| SNES pixel art     | 16-bit (samples, richer sound) |
| Modern pixel art   | Chiptune-influenced with modern mixing, or full orchestral/synth |
| Hi-bit / HD pixel  | Full modern soundtrack          |

### General Audio Principles
- Audio should reinforce gameplay, not compete with it
- Every player action should produce audio feedback
- Silence is a tool: quiet moments make loud moments impactful
- Consistency in style across all audio assets
- Less is more: a few well-designed sounds beat many mediocre ones

---

## Sound Effect Categories

### UI Sounds
- **Menu navigate**: subtle click or blip when moving between options
- **Menu select/confirm**: satisfying confirmation tone
- **Menu cancel/back**: softer, descending tone
- **Error/invalid**: gentle negative feedback (avoid harsh buzzer)
- **Inventory open/close**: page turn, bag rustle, or UI swoosh
- **Item pickup notification**: short chime or sparkle
- **Text appear**: typewriter tick for dialog (optional; some players find it annoying)

Keep UI sounds short (50-200ms), quiet, and non-fatiguing.

### Player Sounds
- **Footsteps**: surface-specific (stone, grass, wood, metal), 2-3 variants each
- **Jump**: whoosh or spring sound
- **Land**: impact proportional to fall height
- **Attack**: weapon-specific (sword slash, bow twang, staff hum)
- **Hit connected**: impact sound (meatier than attack alone)
- **Damage taken**: short pain vocalization or impact
- **Heal**: magical shimmer or gentle chime
- **Death**: dramatic impact, possible vocalization
- **Dash/dodge**: quick whoosh
- **Interact**: click, lever pull, door open (context-dependent)

### Environment Sounds
- **Ambient loops**: wind, water, forest, cave drip, lava bubble, market chatter
- **Doors**: open/close with material-appropriate sound
- **Breakables**: smash/shatter (crate, pot, glass)
- **Switches/levers**: mechanical click/thunk
- **Traps**: warning sound before activation, activation sound
- **Collectibles**: coin clink, gem sparkle, key jingle
- **Checkpoints**: save chime, relief sound

### Enemy Sounds
- **Idle/ambient**: growl, buzz, mechanical hum (varies by enemy)
- **Alert/aggro**: notice the player, shift to attack
- **Attack wind-up**: audio telegraph for fair gameplay (critical for difficulty)
- **Attack release**: swing, projectile fire, slam
- **Damage taken**: pain sound, armor clang
- **Death**: collapse, explosion, fade (should feel satisfying)
- **Boss-specific**: unique sounds for each boss, more dramatic

### Feedback Sounds
- **Level complete**: triumphant jingle (2-4 seconds)
- **Achievement/unlock**: special chime
- **Score popup**: quick ascending tone
- **Combo counter**: escalating pitch with combo count
- **Critical hit**: exaggerated impact + special effect
- **Low health warning**: heartbeat, alarm tone (use sparingly; do not annoy)
- **Timer warning**: ticking, increasing urgency

---

## Godot Audio System

### Audio Nodes

**AudioStreamPlayer**: non-positional, global audio (music, UI sounds)
```gdscript
@onready var music_player: AudioStreamPlayer = $MusicPlayer
@onready var ui_sfx: AudioStreamPlayer = $UISfx

func play_music(stream: AudioStream) -> void:
    music_player.stream = stream
    music_player.play()

func play_ui_sound(stream: AudioStream) -> void:
    ui_sfx.stream = stream
    ui_sfx.play()
```

**AudioStreamPlayer2D**: positional audio in 2D space
```gdscript
@onready var footstep_player: AudioStreamPlayer2D = $FootstepPlayer

# Sound attenuates based on distance from Camera2D (the listener)
# Properties:
#   max_distance: beyond this, sound is silent (default 2000px)
#   attenuation: falloff curve (1.0 = linear, higher = faster falloff)
#   bus: which audio bus to route to
```

**AudioStreamPlayer3D**: positional audio in 3D (not needed for 2D games).

### Audio Streams
- **AudioStreamOggVorbis**: compressed, good for music (.ogg)
- **AudioStreamMP3**: compressed music (.mp3)
- **AudioStreamWAV**: uncompressed, good for short SFX (.wav)
- **AudioStreamRandomizer**: randomly picks from a pool of streams (great for footsteps, impacts)

### Playing Sounds from Code
```gdscript
# One-shot sound effect (simple approach)
func play_sound(stream: AudioStream, volume_db: float = 0.0) -> void:
    var player := AudioStreamPlayer.new()
    player.stream = stream
    player.volume_db = volume_db
    player.bus = "SFX"
    add_child(player)
    player.play()
    player.finished.connect(player.queue_free)

# Positional sound
func play_sound_at(stream: AudioStream, pos: Vector2) -> void:
    var player := AudioStreamPlayer2D.new()
    player.stream = stream
    player.global_position = pos
    player.bus = "SFX"
    add_child(player)
    player.play()
    player.finished.connect(player.queue_free)
```

### AudioStreamRandomizer
Prevents repetitive sound effects:
```
AudioStreamRandomizer resource:
  streams_count = 3
  stream_0 = footstep_01.wav
  stream_1 = footstep_02.wav
  stream_2 = footstep_03.wav
  random_pitch = 1.1  # +/- 10% random pitch
  random_volume_offset_db = 1.0  # +/- 1dB random volume
  playback_mode = "Random (No Repeats)"
```

---

## Audio Bus Layout

### Bus Architecture
```
Master
  +-- Music       (background music)
  +-- SFX         (all sound effects)
  |    +-- Player     (player-specific sounds)
  |    +-- Enemies    (enemy sounds)
  |    +-- Environment (ambient, breakables)
  +-- UI          (menu sounds, notifications)
  +-- Ambient     (looping background atmosphere)
```

### Setting Up Buses in Godot
1. Open the Audio tab at the bottom of the editor
2. Click "Add Bus" for each category
3. Route child buses by setting their "Send" to the parent bus
4. Add effects to buses as needed

### Assigning Buses
```gdscript
audio_player.bus = "SFX"         # route to SFX bus
audio_player.bus = "Music"       # route to Music bus
audio_player.bus = &"Player"     # StringName version
```

### Bus Effects

**Common effects and their uses:**

| Effect          | Use Case                                    |
|-----------------|---------------------------------------------|
| Volume (Amplify)| Adjust bus level                            |
| Limiter         | Prevent clipping on Master bus              |
| Reverb          | Cave/indoor environment feel                |
| Delay           | Echoing spaces, stylistic effect            |
| LowPassFilter   | Muffle sounds (underwater, behind walls)    |
| HighPassFilter   | Thin out sounds (radio, distant)           |
| Chorus          | Thicken/widen sounds                        |
| Distortion      | Retro/chiptune crunch                       |
| Compressor      | Even out dynamic range on SFX bus           |

### Dynamic Bus Effects
```gdscript
# Muffle all sounds when paused or underwater
func set_muffled(enabled: bool) -> void:
    var bus_idx := AudioServer.get_bus_index("SFX")
    var effect_idx := 0  # index of LowPassFilter on the bus
    AudioServer.set_bus_effect_enabled(bus_idx, effect_idx, enabled)

# Adjust bus volume
func set_music_volume(linear: float) -> void:
    var bus_idx := AudioServer.get_bus_index("Music")
    AudioServer.set_bus_volume_db(bus_idx, linear_to_db(linear))
```

---

## Procedural Audio Generation with Python

### sfxr/jsfxr for Retro Sound Effects
Use tools like jsfxr (web-based) or sfxr (desktop) to generate 8-bit/chiptune SFX. Parameters can be exported and generated programmatically.

### Python-Based Generation

```python
"""Generate basic chiptune sound effects using Python."""
import numpy as np
import wave
import struct

SAMPLE_RATE = 44100

def generate_square_wave(freq: float, duration: float, duty: float = 0.5) -> np.ndarray:
    """Generate a square wave with variable duty cycle."""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    signal = np.where(np.mod(t * freq, 1.0) < duty, 1.0, -1.0)
    return signal

def generate_noise(duration: float) -> np.ndarray:
    """Generate white noise (useful for explosions, hits)."""
    samples = int(SAMPLE_RATE * duration)
    return np.random.uniform(-1.0, 1.0, samples)

def apply_envelope(signal: np.ndarray, attack: float, decay: float,
                   sustain: float, release: float) -> np.ndarray:
    """Apply ADSR envelope to a signal."""
    total = len(signal)
    a = int(attack * SAMPLE_RATE)
    d = int(decay * SAMPLE_RATE)
    r = int(release * SAMPLE_RATE)
    s = total - a - d - r

    envelope = np.concatenate([
        np.linspace(0, 1, a),          # Attack
        np.linspace(1, sustain, d),     # Decay
        np.full(max(s, 0), sustain),    # Sustain
        np.linspace(sustain, 0, r),     # Release
    ])
    envelope = envelope[:total]
    return signal * envelope

def frequency_sweep(start_freq: float, end_freq: float,
                    duration: float) -> np.ndarray:
    """Generate a frequency sweep (good for jump, laser, powerup)."""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    freqs = np.linspace(start_freq, end_freq, len(t))
    phase = np.cumsum(freqs / SAMPLE_RATE) * 2 * np.pi
    return np.sin(phase)

def save_wav(filename: str, signal: np.ndarray, volume: float = 0.8) -> None:
    """Save signal as a 16-bit WAV file."""
    signal = np.clip(signal * volume, -1.0, 1.0)
    data = (signal * 32767).astype(np.int16)
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SAMPLE_RATE)
        f.writeframes(data.tobytes())

# Example: Jump sound (rising frequency sweep)
jump = frequency_sweep(200, 600, 0.15)
jump = apply_envelope(jump, 0.01, 0.05, 0.5, 0.05)
save_wav("jump.wav", jump)

# Example: Coin pickup (two quick ascending tones)
t1 = generate_square_wave(800, 0.06, 0.25)
t2 = generate_square_wave(1200, 0.08, 0.25)
silence = np.zeros(int(SAMPLE_RATE * 0.02))
coin = np.concatenate([t1, silence, t2])
coin = apply_envelope(coin, 0.005, 0.02, 0.6, 0.03)
save_wav("coin.wav", coin)

# Example: Hit/damage (noise burst)
hit = generate_noise(0.1)
hit = apply_envelope(hit, 0.005, 0.03, 0.3, 0.04)
save_wav("hit.wav", hit)

# Example: Explosion (low frequency noise with decay)
explosion = generate_noise(0.4) * generate_square_wave(60, 0.4, 0.5)
explosion = apply_envelope(explosion, 0.01, 0.1, 0.4, 0.2)
save_wav("explosion.wav", explosion)
```

---

## Music Integration and Looping

### Music File Formats
- **OGG Vorbis**: preferred for Godot (good compression, loop support)
- **WAV**: uncompressed, fine for short jingles
- **MP3**: supported in Godot 4, but OGG is generally preferred

### Seamless Looping
In Godot, set the loop property on the AudioStream resource:
- For `.ogg`: enable "Loop" in the import settings, set loop begin/end points
- For `.wav`: enable "Loop" in import settings
- Ensure the audio file itself loops cleanly (match waveform at start/end)

### Looping in Import Settings
```
# In the .import file or Import dock:
loop = true
loop_offset = 0.0    # seconds offset for loop start (skip intro)
```

### Music Transition Patterns

```gdscript
# audio_manager.gd (Autoload)
extends Node

@onready var music_a: AudioStreamPlayer = $MusicA
@onready var music_b: AudioStreamPlayer = $MusicB
var active_player: AudioStreamPlayer

func _ready() -> void:
    active_player = music_a

func play_music(stream: AudioStream, fade_duration: float = 1.0) -> void:
    var next_player = music_b if active_player == music_a else music_a
    next_player.stream = stream
    next_player.volume_db = -80.0
    next_player.play()

    var tween := create_tween().set_parallel(true)
    tween.tween_property(active_player, "volume_db", -80.0, fade_duration)
    tween.tween_property(next_player, "volume_db", 0.0, fade_duration)
    tween.chain().tween_callback(active_player.stop)

    active_player = next_player

func stop_music(fade_duration: float = 1.0) -> void:
    var tween := create_tween()
    tween.tween_property(active_player, "volume_db", -80.0, fade_duration)
    tween.tween_callback(active_player.stop)
```

### Adaptive Music
Layer-based approach for dynamic music:
```gdscript
# Multiple AudioStreamPlayers playing in sync
# Fade layers in/out based on game state
@onready var base_layer: AudioStreamPlayer = $BaseLayer
@onready var combat_layer: AudioStreamPlayer = $CombatLayer
@onready var tension_layer: AudioStreamPlayer = $TensionLayer

func _ready() -> void:
    # Start all layers simultaneously, some muted
    base_layer.play()
    combat_layer.play()
    tension_layer.play()
    combat_layer.volume_db = -80.0
    tension_layer.volume_db = -80.0

func enter_combat() -> void:
    var tween := create_tween()
    tween.tween_property(combat_layer, "volume_db", 0.0, 0.5)

func exit_combat() -> void:
    var tween := create_tween()
    tween.tween_property(combat_layer, "volume_db", -80.0, 1.0)
```

---

## Spatial Audio in 2D

### How It Works
- `AudioStreamPlayer2D` position relative to the listener determines volume and panning
- The listener is automatically the current `Camera2D`
- Enable `Listener2D` node for custom listener positioning (rare in 2D)

### Configuration
```gdscript
# AudioStreamPlayer2D properties
max_distance = 1000     # pixels; no sound beyond this
attenuation = 1.0       # 1.0 = linear, 2.0 = quadratic (faster falloff)
max_polyphony = 4       # concurrent plays of the same sound
panning_strength = 1.0  # 0 = no panning, 1 = full stereo panning
```

### Practical Guidelines
- Environment sounds (torches, water): `max_distance` = 300-500px
- Enemy sounds: `max_distance` = 500-800px
- Explosions, loud events: `max_distance` = 1000-2000px
- Keep `attenuation` at 1.0-2.0 for natural falloff
- Panning adds spatial awareness; keep at 1.0 for most sounds

---

## Volume Mixing Guidelines

### Reference Levels (relative to Master)

| Bus         | Level (dB) | Notes                                |
|-------------|------------|--------------------------------------|
| Master      | 0 dB       | Reference level                      |
| Music       | -6 to -10  | Background; should not overpower SFX |
| SFX         | -3 to -6   | Clear and present                    |
| Player SFX  | 0 to -3    | Loudest SFX category                 |
| Enemy SFX   | -3 to -6   | Slightly quieter than player         |
| Environment | -6 to -12  | Background atmosphere                |
| Ambient     | -10 to -15 | Subtle, continuous                   |
| UI          | -6 to -10  | Present but not jarring              |

### Mixing Tips
- Player sounds should be the loudest individual SFX (player agency)
- Music should never mask critical gameplay audio
- Use a limiter on the Master bus to prevent clipping
- Test with headphones AND speakers
- Test at low volume: important sounds should still be audible
- Provide separate volume sliders for Music, SFX, and Master in settings

### Volume Settings Implementation
```gdscript
# settings.gd
func set_master_volume(value: float) -> void:
    AudioServer.set_bus_volume_db(
        AudioServer.get_bus_index("Master"),
        linear_to_db(value)
    )

func set_music_volume(value: float) -> void:
    AudioServer.set_bus_volume_db(
        AudioServer.get_bus_index("Music"),
        linear_to_db(value)
    )

func set_sfx_volume(value: float) -> void:
    AudioServer.set_bus_volume_db(
        AudioServer.get_bus_index("SFX"),
        linear_to_db(value)
    )

# Use linear 0.0-1.0 sliders in UI; convert to dB internally
# linear_to_db(0.0) = -inf, linear_to_db(0.5) = -6dB, linear_to_db(1.0) = 0dB

func toggle_mute(bus_name: String) -> void:
    var idx := AudioServer.get_bus_index(bus_name)
    AudioServer.set_bus_mute(idx, not AudioServer.is_bus_mute(idx))
```

---

## Free Audio Resources and Tools

### Sound Effect Tools
- **jsfxr** (jsfxr.frozenfractal.com): web-based retro SFX generator, excellent for chiptune
- **sfxr**: desktop version of jsfxr
- **ChipTone** (sfbgames.itch.io/chiptone): web-based, more control than sfxr
- **Bfxr**: expanded sfxr with more waveforms
- **Audacity**: free audio editor for trimming, effects, and mastering

### Music Tools
- **Bosca Ceoil** (boscaceoil.net): simple chiptune music maker
- **FamiTracker**: NES-authentic chiptune tracker (Windows)
- **LMMS**: free full DAW (Digital Audio Workstation)
- **Furnace**: multi-system chiptune tracker
- **BeepBox** (beepbox.co): web-based chiptune music maker

### Free Sound Libraries
- **Freesound.org**: massive library of CC-licensed sounds
- **OpenGameArt.org**: game-specific audio and music
- **Kenney.nl**: public domain game assets including audio
- **Incompetech** (Kevin MacLeod): royalty-free music (CC BY)

### File Format Recommendations
- SFX: export as WAV (16-bit, 44100 Hz), let Godot handle compression
- Music: export as OGG Vorbis (quality 6-8) for compressed, WAV for lossless
- Keep source/project files separate from exported game audio
- Normalize all audio to -1 dB peak before export to prevent clipping
