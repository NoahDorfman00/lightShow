# Architecture Overview

This document explains how the Wanamaker Christmas Light Show system is structured.

## System Components

### 1. Main Application (`main.py`)

The entry point that creates the Arcade window and coordinates all systems:
- `LightShowWindow`: Main window class
- Initializes `SceneManager` and `AudioManager`
- Handles input (keyboard controls)
- Updates and renders the scene

### 2. Sprite Management (`sprite_manager.py`)

Handles all sprite-related functionality:

**LightBulb**: Individual light bulb representation
- Stores position (x, y), color, and on/off state
- Can be turned on/off independently

**LightSprite**: A collection of light bulbs forming a character/item
- Loads sprite images (PNG pixel art)
- Automatically extracts light bulb positions from images
- Supports "parts" - named groups of bulbs for animation
- Can animate parts independently (e.g., waving arms)

**SpriteManager**: Manages all sprites in the scene
- Stores sprite collection
- Handles drawing order
- Updates all sprites

### 3. Scene Management (`scene_manager.py`)

Orchestrates animation sequences:

**AnimationKeyframe**: Single animation event
- Time: When the event occurs (seconds from scene start)
- Action: What to do (turn_on, turn_off, set_visible, move_part)
- Target: Which sprite/part to affect
- Value: Action parameters

**Scene**: A collection of keyframes forming an animation sequence
- Has a duration
- Executes keyframes in sequence
- Can sync to audio timing

**SceneManager**: Manages multiple scenes
- Loads scenes from JSON files
- Plays scenes in sequence
- Handles scene transitions and looping
- Synchronizes with audio

### 4. Audio Management (`audio_manager.py`)

Handles audio playback and synchronization:
- Loads and plays audio files (MP3, WAV, OGG)
- Tracks playback position
- Provides pause/resume/restart functionality
- Sends timing information to SceneManager for sync

### 5. Configuration (`config.py`)

Centralized configuration:
- Window dimensions
- Display settings (scale, colors)
- File paths
- Animation and audio settings

## Data Flow

```
User Input → Main Window
                ↓
        SceneManager.update()
                ↓
        Scene.update() → Execute Keyframes
                ↓
        SpriteManager → Update Sprites
                ↓
        LightSprite → Update Bulb States
                ↓
        Main Window.draw() → Render Scene
```

## Sprite Loading Process

1. **Image File**: PNG pixel art in `assets/sprites/`
2. **Automatic Extraction**: System scans image for non-black pixels
3. **Bulb Creation**: Each non-black pixel becomes a `LightBulb`
4. **Coordinate System**: Pixels converted to centered coordinates
5. **Part Definition**: User defines parts in scene JSON (optional)
6. **Animation Ready**: Sprite can now be animated via keyframes

## Animation Sequence Flow

1. **Scene JSON**: Define sprites, positions, and keyframes
2. **Scene Loading**: SceneManager parses JSON and creates Scene objects
3. **Keyframe Execution**: As time progresses, keyframes trigger
4. **Sprite Updates**: Keyframes modify sprite/bulb states
5. **Rendering**: Updated sprites drawn to screen

## Audio Synchronization

The system supports two timing modes:
1. **Internal Timing**: Uses delta_time for animation (for testing without audio)
2. **Audio Sync**: Uses audio playback position for precise synchronization

When audio is available, the SceneManager syncs scene timing to the audio position, ensuring animations stay in sync with narration and music.

## Extension Points

To add new features:

**New Actions**: Add to `AnimationKeyframe.execute()` in `scene_manager.py`

**New Sprite Types**: Extend `LightSprite` class in `sprite_manager.py`

**Audio Formats**: Modify `AudioManager` in `audio_manager.py`

**Display Modes**: Add settings to `config.py` and update `main.py`

## File Organization

```
lightShow/
├── main.py                 # Entry point
├── config.py               # Configuration
├── sprite_manager.py       # Sprite system
├── scene_manager.py        # Animation system
├── audio_manager.py        # Audio system
├── assets/
│   └── sprites/           # Sprite images
├── audio/                 # Audio files
├── scenes/                # Scene JSON files
├── examples/              # Example code
└── docs/                  # Documentation
```
