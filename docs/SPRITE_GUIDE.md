# Sprite Creation Guide

This guide explains how to create and use sprites for the Wanamaker Christmas Light Show.

## Sprite Format

Sprites are pixel art images where each non-black pixel represents a light bulb. The sprites should be:
- Low resolution (e.g., 16x16, 32x32, 64x64 pixels)
- Simple pixel art style
- Saved as PNG files in `assets/sprites/`

## Creating Sprites

### Method 1: Using a Pixel Art Editor

1. Create a new image in a pixel art editor (Piskel, Aseprite, GIMP, etc.)
2. Set the canvas size (e.g., 32x32 for a character)
3. Draw your design using white/colored pixels for lights
4. Save as PNG in `assets/sprites/your_sprite_name.png`

### Method 2: Programmatically

See `examples/create_simple_snowflake.py` for an example of creating sprites with code.

## Sprite Parts

For animations (like waving arms), you need to define "parts" - groups of light bulbs that can be controlled together.

Parts are defined in the scene JSON file:

```json
{
  "name": "reindeer_01",
  "parts": {
    "body": [0, 1, 2, 3],
    "head": [4, 5],
    "left_arm": [6, 7, 8],
    "right_arm": [9, 10, 11]
  }
}
```

The numbers are indices of light bulbs in the sprite (in order of creation/loading).

## Animation Examples

### Simple On/Off

```json
{
  "time": 1.0,
  "action": "turn_on",
  "target": "snowflake_01",
  "value": true
}
```

### Animate a Part

```json
{
  "time": 2.0,
  "action": "turn_on",
  "target": "reindeer_01:left_arm",
  "value": true
}
```

This turns on only the "left_arm" part of the "reindeer_01" sprite.

### Movement Animation

For moving parts (like waving), you'll need to create multiple keyframes:

```json
{
  "time": 2.0,
  "action": "turn_off",
  "target": "reindeer_01:left_arm",
  "value": ["arm_down"]
},
{
  "time": 2.1,
  "action": "turn_on",
  "target": "reindeer_01:left_arm",
  "value": ["arm_up"]
}
```

This creates a "waving" effect by switching between different bulb positions.
