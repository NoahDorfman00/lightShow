"""
Sprite management system for light show characters.
Each sprite represents a character/item made of individual lights.
"""
import arcade
from typing import Dict, List, Tuple, Optional
from config import LIGHT_ON_COLOR, LIGHT_OFF_COLOR, get_sprite_scale
import os


class LightBulb:
    """Represents a single light bulb with on/off state."""
    
    def __init__(self, x: int, y: int, color: Tuple[int, int, int] = LIGHT_ON_COLOR):
        self.x = x
        self.y = y
        self.color = color
        self.on = True
        self.default_color = color
    
    def set_state(self, on: bool):
        """Set the light bulb on or off."""
        self.on = on
    
    def set_color(self, color: Tuple[int, int, int]):
        """Set the color of the light bulb."""
        self.color = color
        self.default_color = color


class LightSprite:
    """
    A sprite made up of individual light bulbs.
    Supports pixel art style and can animate parts (groups of bulbs).
    """
    
    def __init__(self, sprite_name: str, position: Tuple[float, float] = (0, 0)):
        self.sprite_name = sprite_name
        self.position = position  # Position in screen coordinates
        self.scale = get_sprite_scale()  # Dynamic scale based on window size
        self.bulbs: List[LightBulb] = []
        self.parts: Dict[str, List[int]] = {}  # Part name -> list of bulb indices
        self.part_positions: Dict[str, Dict[str, List[int]]] = {}  # Part name -> {position_name: [indices]}
        self.current_part_positions: Dict[str, str] = {}  # Part name -> current position name
        self.visible = True
        
        # Create placeholder sprite (will be replaced with actual image loading)
        self.sprite = None
        self._load_sprite()
    
    def update_scale(self):
        """Update sprite scale when window size changes."""
        self.scale = get_sprite_scale()
        # Update sprite scale if it exists
        if self.sprite is not None:
            self.sprite.scale = self.scale
    
    def _load_sprite(self):
        """Load the sprite image and extract light bulb positions."""
        # Try to load from file
        sprite_path = os.path.join("assets", "sprites", f"{self.sprite_name}.png")
        
        if os.path.exists(sprite_path):
            # Load actual sprite image
            try:
                from PIL import Image
                img = Image.open(sprite_path)
                width, height = img.size
                
                # Create arcade sprite for display (scale will be set dynamically)
                self.sprite = arcade.Sprite(
                    sprite_path,
                    scale=get_sprite_scale(),
                    center_x=self.position[0],
                    center_y=self.position[1]
                )
                
                # Extract bulb positions from image using coordinate-based indexing
                # Index system: index = row * width + col
                # Pixel editor saves: canvas[row][col] -> image[col, row] (no flip)
                # So image y = canvas row, image x = canvas col
                # Index = y * width + x
                pixels = img.load()
                center_x, center_y = width // 2, height // 2
                
                # Create bulbs for ALL pixel positions in correct order
                # Process in the same order as pixel editor (top row first, left to right)
                # This ensures indices match: index = row * width + col
                for y in range(height):
                    for x in range(width):
                        pixel = pixels[x, y]
                        # Handle RGBA or RGB
                        color = (0, 0, 0)  # Default to black (off)
                        on_state = False
                        
                        if isinstance(pixel, tuple):
                            if len(pixel) >= 3:
                                r, g, b = pixel[0], pixel[1], pixel[2]
                                # If pixel is not black (or very dark), it's a light bulb
                                if r > 10 or g > 10 or b > 10:
                                    color = (r, g, b)
                                    on_state = True
                        
                        # Convert to relative coordinates (centered at 0,0)
                        # Image y=0 is top row, but Arcade y=0 is bottom, so we need to flip Y
                        rel_x = x - center_x
                        # Flip Y: image y=0 (top) should become positive rel_y for Arcade
                        # Image y=height-1 (bottom) should become negative rel_y
                        rel_y = -(y - center_y)  # Flip Y axis for Arcade coordinate system
                        
                        # Add bulb at this position (even if black/off)
                        # Index is implicit: bulbs are added in order (y * width + x) = (row * width + col)
                        bulb = LightBulb(rel_x, rel_y, color)
                        bulb.on = on_state
                        self.bulbs.append(bulb)
                img.close()
            except ImportError:
                # PIL not available, use arcade's image loading
                self.sprite = arcade.Sprite(
                    sprite_path,
                    scale=get_sprite_scale(),
                    center_x=self.position[0],
                    center_y=self.position[1]
                )
                # Without PIL, we can't extract bulbs automatically
                # User will need to define them manually or add them programmatically
            except Exception as e:
                print(f"Error loading sprite {self.sprite_name}: {e}")
                self._create_placeholder()
        else:
            # Create a placeholder sprite for development
            self._create_placeholder()
    
    def _create_placeholder(self):
        """Create a placeholder sprite for testing."""
        # Don't create a sprite placeholder - we'll just draw bulbs
        # This allows the system to work without sprite files
        self.sprite = None
        # Add a few test bulbs so something shows up
        if not self.bulbs:
            self.add_bulb(0, 0)
            self.add_bulb(-5, 0)
            self.add_bulb(5, 0)
            self.add_bulb(0, -5)
            self.add_bulb(0, 5)
    
    def add_bulb(self, x: int, y: int, color: Tuple[int, int, int] = LIGHT_ON_COLOR):
        """Add a light bulb to this sprite."""
        bulb = LightBulb(x, y, color)
        self.bulbs.append(bulb)
    
    def define_part(self, part_name: str, bulb_indices: List[int]):
        """Define a named part (group of bulbs) for animation."""
        self.parts[part_name] = bulb_indices
        # Set default position if not already set
        if part_name not in self.current_part_positions:
            self.current_part_positions[part_name] = "default"
    
    def define_part_position(self, part_name: str, position_name: str, bulb_indices: List[int]):
        """Define a specific position for a part (e.g., "right_arm" -> "up" position)."""
        if part_name not in self.part_positions:
            self.part_positions[part_name] = {}
        self.part_positions[part_name][position_name] = bulb_indices
    
    def set_part_state(self, part_name: str, on: bool):
        """Turn a specific part on or off."""
        if part_name in self.parts:
            for index in self.parts[part_name]:
                if 0 <= index < len(self.bulbs):
                    self.bulbs[index].set_state(on)
    
    def move_part_to_position(self, part_name: str, position_name: str):
        """Move a part to a specific position (turns off current, turns on new)."""
        if part_name not in self.part_positions:
            return
        
        positions = self.part_positions[part_name]
        if position_name not in positions:
            return
        
        # Turn off all bulbs that are part of this part (from any position)
        # First, turn off all bulbs in all defined positions for this part
        for pos_name, indices in positions.items():
            for index in indices:
                if 0 <= index < len(self.bulbs):
                    self.bulbs[index].set_state(False)
        
        # Turn on bulbs in the new position
        for index in positions[position_name]:
            if 0 <= index < len(self.bulbs):
                self.bulbs[index].set_state(True)
        
        # Update current position
        self.current_part_positions[part_name] = position_name
    
    def cycle_part_position(self, part_name: str, position_names: List[str]):
        """Cycle a part through a list of positions (for animation)."""
        if part_name not in self.part_positions:
            return
        
        if not position_names:
            return
        
        # Get current position
        current_pos = self.current_part_positions.get(part_name, "default")
        
        # Find current position index in the list
        try:
            current_idx = position_names.index(current_pos)
            # Move to next position (wrap around)
            next_idx = (current_idx + 1) % len(position_names)
        except ValueError:
            # Current position not in list, start with first
            next_idx = 0
        
        next_position = position_names[next_idx]
        self.move_part_to_position(part_name, next_position)
    
    def set_all_bulbs(self, on: bool):
        """Set all bulbs on or off."""
        for bulb in self.bulbs:
            bulb.set_state(on)
    
    def draw(self):
        """Draw the sprite and its light bulbs."""
        if not self.visible:
            return
        
        # Draw sprite base image (if it exists and is valid)
        if self.sprite is not None and hasattr(self.sprite, 'draw'):
            try:
                self.sprite.draw()
            except Exception:
                # If sprite drawing fails, just skip it
                pass
        
        # Draw individual light bulbs
        for bulb in self.bulbs:
            if bulb.on:
                # Draw the bulb at its position
                arcade.draw_circle_filled(
                    self.position[0] + bulb.x * self.scale,
                    self.position[1] + bulb.y * self.scale,
                    self.scale / 2,
                    bulb.color
                )
    
    def update(self, delta_time: float):
        """Update sprite state (for animations)."""
        pass


class SpriteManager:
    """Manages all sprites in the light show."""
    
    def __init__(self):
        self.sprites: Dict[str, LightSprite] = {}
        self.sprite_order: List[str] = []  # Drawing order
    
    def add_sprite(self, sprite_name: str, position: Tuple[float, float]) -> LightSprite:
        """Add a sprite to the manager."""
        sprite = LightSprite(sprite_name, position)
        self.sprites[sprite_name] = sprite
        if sprite_name not in self.sprite_order:
            self.sprite_order.append(sprite_name)
        return sprite
    
    def get_sprite(self, sprite_name: str) -> Optional[LightSprite]:
        """Get a sprite by name."""
        return self.sprites.get(sprite_name)
    
    def draw_all(self):
        """Draw all sprites in order."""
        for sprite_name in self.sprite_order:
            if sprite_name in self.sprites:
                self.sprites[sprite_name].draw()
    
    def update_all(self, delta_time: float):
        """Update all sprites."""
        for sprite in self.sprites.values():
            sprite.update(delta_time)
