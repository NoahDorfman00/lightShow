# Quick Start Guide

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python main.py
```

Controls:
- `ESC` - Exit
- `SPACE` - Pause/Resume audio
- `R` - Reset/Restart show

## Creating Your First Sprite

### Step 1: Create a Pixel Art Sprite

1. Use a pixel art editor (Piskel, Aseprite, GIMP, etc.)
2. Create a small image (e.g., 32x32 pixels)
3. Draw your character/object using white or colored pixels
   - Each pixel = one light bulb
   - Black pixels = no light
   - Colored pixels = colored light
4. Save as PNG in `assets/sprites/your_sprite_name.png`

Example: A simple snowflake
- Create a 16x16 pixel image
- Draw a cross pattern in white
- Add diagonal lines for 8 arms
- Save as `snowflake_01.png`

### Step 2: Define Your Scene

Edit `scenes/scene_01.json` or create a new scene file:

```json
{
  "name": "My First Scene",
  "start_time": 0.0,
  "sprites": [
    {
      "name": "snowflake_01",
      "x": 960,
      "y": 540,
      "visible": false,
      "parts": {
        "center": [0],
        "arm1": [1, 2, 3],
        "arm2": [4, 5, 6]
      }
    }
  ],
  "keyframes": [
    {
      "time": 0.5,
      "action": "turn_on",
      "target": "snowflake_01",
      "value": true
    },
    {
      "time": 1.0,
      "action": "set_visible",
      "target": "snowflake_01",
      "value": true
    }
  ]
}
```

### Step 3: Add Audio (Optional)

Place your audio file in the `audio/` directory and name it `main_show.mp3`

The application will automatically load and play it if available.

## Understanding Parts

When you create a sprite image, the system automatically extracts light bulb positions:
- Bulb indices are assigned in reading order (left to right, top to bottom)
- The center pixel is typically index 0 or near 0
- Use these indices to define "parts" for animation

Example: A character with waving arms
- Define "left_arm" as bulbs [10, 11, 12]
- Define "right_arm" as bulbs [13, 14, 15]
- Turn arms on/off independently for waving animation

## Animation Techniques

### Blinking Effect
```json
{"time": 1.0, "action": "turn_on", "target": "sprite_01", "value": true},
{"time": 1.2, "action": "turn_off", "target": "sprite_01", "value": true},
{"time": 1.4, "action": "turn_on", "target": "sprite_01", "value": true}
```

### Waving Arm
```json
{"time": 2.0, "action": "turn_on", "target": "character_01:arm_down", "value": true},
{"time": 2.1, "action": "turn_off", "target": "character_01:arm_down", "value": true},
{"time": 2.1, "action": "turn_on", "target": "character_01:arm_up", "value": true}
```

### Sequential Reveal
```json
{"time": 0.0, "action": "turn_on", "target": "sprite_01", "value": ["part1"]},
{"time": 0.5, "action": "turn_on", "target": "sprite_01", "value": ["part2"]},
{"time": 1.0, "action": "turn_on", "target": "sprite_01", "value": ["part3"]}
```

## Tips

1. **Start Simple**: Begin with basic on/off animations before complex movements
2. **Low Resolution**: Keep sprites small (16x16 to 64x64) for pixel art charm
3. **Test Often**: Run the application frequently to see your changes
4. **Use Parts**: Define parts early - it makes animations much easier
5. **Timing**: Sync keyframes with your audio track for best results

## Troubleshooting

**Sprite not appearing?**
- Check that the sprite file exists in `assets/sprites/`
- Verify the filename matches exactly (case-sensitive)
- Ensure the sprite has non-black pixels

**Audio not playing?**
- Check that `audio/main_show.mp3` exists
- Verify audio format is supported (MP3, WAV, OGG)
- Check console for error messages

**Sprites not animating?**
- Verify keyframe times are correct
- Check that sprite names match in keyframes
- Ensure parts are defined correctly
