# Wanamaker Philadelphia Christmas Light Show

A Python-based recreation of the Wanamaker Philadelphia Christmas Light Show using Python Arcade. This project creates a 2D animation system that can be displayed on a Raspberry Pi screen, synchronized with audio narration and music.

## Features

- Pixel art style sprites representing Christmas light characters
- Animation sequences with customizable timing
- Individual light bulb control (on/off states)
- Moving parts animation (e.g., waving arms)
- Audio synchronization with narration and music
- Scene-based animation management
- Raspberry Pi compatible

## Project Structure

```
lightShow/
├── main.py              # Main application entry point
├── config.py            # Configuration settings
├── sprites/             # Sprite definitions and animations
├── scenes/              # Scene definitions and sequences
├── audio/               # Audio files (music, narration)
├── assets/              # Sprite images and resources
└── requirements.txt     # Python dependencies
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

## Creating Sprites

Sprites are created as pixel art images where each "pixel" represents a light bulb. Use a sprite editor to create low-resolution images that will be scaled up for display.

## Animation Sequences

Animation sequences are defined in JSON format, allowing you to specify:
- Which sprites appear in each scene
- Timing of light state changes
- Movement animations (parts turning on/off)
- Scene transitions
