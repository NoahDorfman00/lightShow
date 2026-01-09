"""
Configuration settings for the light show application.
"""
import os

# Window settings
WINDOW_WIDTH = 405
WINDOW_HEIGHT = 720
WINDOW_TITLE = "Wanamaker Christmas Light Show"
FULLSCREEN = False  # Set to True for Raspberry Pi display

# Display settings
BACKGROUND_COLOR = (0, 0, 0)  # Black background

# Reference resolution for scaling (portrait 9:16)
# All positions and sizes will scale based on this
REFERENCE_WIDTH = 800*9/16
REFERENCE_HEIGHT = 800

# Base sprite scale (will be adjusted based on window size)
BASE_SPRITE_SCALE = 4  # Scale factor for pixel art sprites at reference resolution

def get_sprite_scale():
    """Calculate sprite scale based on current window size."""
    return BASE_SPRITE_SCALE * min(WINDOW_WIDTH / REFERENCE_WIDTH, WINDOW_HEIGHT / REFERENCE_HEIGHT)

def to_screen_x(relative_x: float) -> float:
    """Convert relative x position (0.0-1.0) to screen x coordinate."""
    return relative_x * WINDOW_WIDTH

def to_screen_y(relative_y: float) -> float:
    """Convert relative y position (0.0-1.0) to screen y coordinate."""
    return relative_y * WINDOW_HEIGHT

def from_screen_x(absolute_x: float) -> float:
    """Convert absolute x coordinate to relative position (0.0-1.0)."""
    return absolute_x / WINDOW_WIDTH if WINDOW_WIDTH > 0 else 0.0

def from_screen_y(absolute_y: float) -> float:
    """Convert absolute y coordinate to relative position (0.0-1.0)."""
    return absolute_y / WINDOW_HEIGHT if WINDOW_HEIGHT > 0 else 0.0

# Paths
ASSETS_DIR = "assets"
SPRITES_DIR = os.path.join(ASSETS_DIR, "sprites")
AUDIO_DIR = "audio"
SCENES_DIR = "scenes"

# Animation settings
FPS = 60  # Frames per second
ANIMATION_SPEED = 1.0  # Speed multiplier for animations

# Audio settings
AUDIO_ENABLED = True
AUDIO_VOLUME = 1.0  # 0.0 to 1.0

# Light show specific settings
LIGHT_ON_COLOR = (255, 255, 255)  # White for lit bulbs
LIGHT_OFF_COLOR = (0, 0, 0)  # Black for unlit bulbs
GLOW_INTENSITY = 1.2  # Brightness multiplier for lit lights
