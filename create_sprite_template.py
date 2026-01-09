"""
Helper script to create template pixel art sprites for the light show.
This creates simple placeholder sprites that you can edit with a pixel art editor.
"""
import arcade
from config import SPRITE_SCALE
import os


def create_simple_sprite(name: str, width: int, height: int, pattern: str = "solid"):
    """
    Create a simple sprite template.
    
    Args:
        name: Sprite name
        width: Width in pixels
        height: Height in pixels
        pattern: Pattern type ("solid", "grid", "cross")
    """
    # Create image
    image = arcade.Image(width, height)
    
    # Draw pattern
    for x in range(width):
        for y in range(height):
            if pattern == "solid":
                image.set_pixel(x, y, (255, 255, 255))
            elif pattern == "grid":
                if x % 2 == 0 and y % 2 == 0:
                    image.set_pixel(x, y, (255, 255, 255))
                else:
                    image.set_pixel(x, y, (0, 0, 0))
            elif pattern == "cross":
                if x == width // 2 or y == height // 2:
                    image.set_pixel(x, y, (255, 255, 255))
                else:
                    image.set_pixel(x, y, (0, 0, 0))
    
    # Save
    sprite_dir = os.path.join("assets", "sprites")
    os.makedirs(sprite_dir, exist_ok=True)
    filepath = os.path.join(sprite_dir, f"{name}.png")
    image.save(filepath)
    print(f"Created sprite template: {filepath}")


if __name__ == "__main__":
    # Example: Create a simple snowflake template
    create_simple_sprite("snowflake_01", 16, 16, "cross")
    print("\nYou can now edit this sprite with a pixel art editor like:")
    print("- Piskel (online)")
    print("- Aseprite (paid)")
    print("- GIMP (free)")
    print("- Or any image editor that supports pixel art")
