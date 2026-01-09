# Scaling and Resolution Guide

The light show system now uses **relative positioning and automatic scaling**, making it easy to switch between different display sizes without modifying scene files.

## How It Works

### Relative Coordinates (0.0 to 1.0)

In scene JSON files, sprite positions use relative coordinates:
- **x: 0.0** = Left edge of screen
- **x: 0.5** = Center horizontally
- **x: 1.0** = Right edge of screen
- **y: 0.0** = Bottom of screen
- **y: 0.5** = Center vertically
- **y: 1.0** = Top of screen

### Example

```json
{
  "name": "snowflake_01",
  "x": 0.5,    // Center horizontally (50% from left)
  "y": 0.7,    // 70% from bottom (near top)
  "visible": false
}
```

This sprite will always appear at the center horizontally and 70% up from the bottom, regardless of window size.

## Changing Window Size

To change the display resolution, simply update `WINDOW_WIDTH` and `WINDOW_HEIGHT` in `config.py`:

```python
# For testing on MacBook
WINDOW_WIDTH = 405
WINDOW_HEIGHT = 720

# For Raspberry Pi with vertical monitor (e.g., 1080x1920)
WINDOW_WIDTH = 1080
WINDOW_HEIGHT = 1920
```

Everything will automatically scale to fit!

## Automatic Sprite Scaling

Sprites automatically scale based on window size. The system uses a reference resolution (currently 405x720) and scales everything proportionally:

- **Smaller window** = Smaller sprites
- **Larger window** = Larger sprites
- **Aspect ratio preserved** = Sprites maintain their shape

## Legacy Absolute Coordinates

The system still supports absolute pixel coordinates for backwards compatibility. If you use coordinates greater than 1.0, they'll be treated as absolute pixels:

```json
{
  "x": 960,  // Absolute: 960 pixels from left
  "y": 540   // Absolute: 540 pixels from bottom
}
```

However, **relative coordinates (0.0-1.0) are recommended** for portability.

## Tips

1. **Always use relative coordinates** (0.0-1.0) when creating new scenes
2. **Test at different resolutions** to ensure everything looks good
3. **Reference resolution** is set in `config.py` - adjust `REFERENCE_WIDTH` and `REFERENCE_HEIGHT` if needed
4. **Base sprite scale** can be adjusted in `config.py` - `BASE_SPRITE_SCALE` controls how large sprites appear
