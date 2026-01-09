# Pixel Art Editor Guide

A simple built-in pixel art editor for creating sprites for your light show.

## Running the Editor

```bash
python pixel_editor.py
```

## Features

### Canvas
- **32x32 pixel grid** - Perfect for pixel art sprites
- **Click to paint** - Left click to draw
- **Drag to draw** - Hold and drag to draw continuous lines
- **Grid overlay** - Visual grid helps with precise placement

### Color Palette
- **10 predefined colors** including:
  - White, Red, Green, Blue
  - Yellow, Magenta, Cyan, Orange
  - Gray, Black (for erasing)
- **Click a color** to select it
- **Selected color** is highlighted with yellow border

### Controls

| Key | Action |
|-----|--------|
| **Mouse Click** | Draw pixel with selected color |
| **Mouse Drag** | Draw continuous line |
| **SPACE** | Clear entire canvas |
| **S** | Save sprite |
| **A-Z, 0-9, _** | Type sprite name |
| **BACKSPACE** | Clear sprite name (start typing) |
| **ESC** | Exit editor |

### Saving Sprites

1. **Type a sprite name** using the keyboard (e.g., `snowflake_01`)
2. **Press S** to save
3. Sprite is saved to `assets/sprites/sprite_name.png`
4. The sprite will be automatically available in your light show scenes!

### Tips

1. **Start simple** - Create basic shapes first
2. **Use black for erasing** - Select black and click to erase pixels
3. **Plan your design** - Sketch on paper first if needed
4. **Naming convention** - Use descriptive names like `snowflake_01`, `reindeer_01`
5. **Test in viewer** - Use `utils/sprite_viewer.py` to preview your sprite

### Example Workflow

1. Run `python pixel_editor.py`
2. Select white color
3. Draw a simple snowflake pattern
4. Type `snowflake_01` using keyboard
5. Press **S** to save
6. Close editor
7. The sprite is now ready to use in your scenes!

### Creating Sprites for Parts

When creating sprites with moving parts (like waving arms):

1. Draw the **base position** first
2. Save as `character_base.png`
3. Clear canvas (SPACE)
4. Draw the **alternate position** (e.g., arm up)
5. Save as `character_arm_up.png`
6. In your scene, use keyframes to switch between sprites for animation

### Troubleshooting

**Sprite not appearing after save?**
- Check that the filename doesn't have invalid characters
- Verify it saved to `assets/sprites/` directory
- Make sure you have at least one non-black pixel

**Can't type sprite name?**
- Press BACKSPACE first to clear the default name
- Then type your sprite name
- Letters, numbers, and underscores are supported

**Want larger canvas?**
- Edit `self.grid_size` in `pixel_editor.py` (currently 32)
- You may need to adjust window size too
