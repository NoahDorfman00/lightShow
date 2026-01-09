"""
Utility script to visualize sprites and their light bulb positions.
Helpful for debugging and understanding sprite structure.
"""
import arcade
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sprite_manager import SpriteManager, LightSprite
from config import WINDOW_WIDTH, WINDOW_HEIGHT, SPRITE_SCALE


class SpriteViewerWindow(arcade.Window):
    """Window to preview sprites and their bulb positions."""
    
    def __init__(self, sprite_name: str):
        super().__init__(800, 600, f"Sprite Viewer: {sprite_name}")
        self.sprite_name = sprite_name
        self.sprite_manager = SpriteManager()
        self.sprite = None
        
    def setup(self):
        """Load and display the sprite."""
        # Create sprite at center
        self.sprite = self.sprite_manager.add_sprite(
            self.sprite_name, 
            (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        )
        
        # Print sprite info
        print(f"\nSprite: {self.sprite_name}")
        print(f"Total bulbs: {len(self.sprite.bulbs)}")
        print(f"Parts: {list(self.sprite.parts.keys())}")
        print("\nBulb positions (relative to center):")
        for i, bulb in enumerate(self.sprite.bulbs):
            print(f"  [{i}] ({bulb.x}, {bulb.y}) - {bulb.color}")
        
        if self.sprite.parts:
            print("\nPart definitions:")
            for part_name, indices in self.sprite.parts.items():
                print(f"  {part_name}: {indices}")
    
    def on_draw(self):
        """Draw the sprite."""
        arcade.start_render()
        arcade.set_background_color((20, 20, 20))
        
        # Draw grid
        center_x, center_y = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        arcade.draw_line(center_x - 100, center_y, center_x + 100, center_y, (50, 50, 50))
        arcade.draw_line(center_x, center_y - 100, center_x, center_y + 100, (50, 50, 50))
        
        # Draw sprite
        if self.sprite:
            self.sprite.draw()
            
            # Draw bulb indices
            for i, bulb in enumerate(self.sprite.bulbs):
                if bulb.on:
                    x = self.sprite.position[0] + bulb.x * SPRITE_SCALE
                    y = self.sprite.position[1] + bulb.y * SPRITE_SCALE
                    arcade.draw_text(
                        str(i),
                        x + 5,
                        y + 5,
                        (100, 100, 100),
                        font_size=10
                    )
    
    def on_key_press(self, key, modifiers):
        """Handle keyboard input."""
        if key == arcade.key.ESCAPE:
            arcade.close_window()


def main():
    """Run the sprite viewer."""
    if len(sys.argv) < 2:
        print("Usage: python sprite_viewer.py <sprite_name>")
        print("Example: python sprite_viewer.py snowflake_01")
        return
    
    sprite_name = sys.argv[1]
    window = SpriteViewerWindow(sprite_name)
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
