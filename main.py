"""
Main application entry point for the Wanamaker Christmas Light Show.
"""
import arcade
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE,
    FULLSCREEN, BACKGROUND_COLOR, FPS
)
from scene_manager import SceneManager
from audio_manager import AudioManager


class LightShowWindow(arcade.Window):
    """Main window for the light show application."""
    
    def __init__(self):
        """Initialize the window."""
        super().__init__(
            WINDOW_WIDTH, 
            WINDOW_HEIGHT, 
            WINDOW_TITLE,
            fullscreen=FULLSCREEN
        )
        
        arcade.set_background_color(BACKGROUND_COLOR)
        
        # Initialize managers
        self.scene_manager = SceneManager()
        self.audio_manager = AudioManager()
        
        # Timing
        self.total_time = 0.0
        
    def setup(self):
        """Set up the game. Called after window initialization."""
        self.scene_manager.setup()
        
        # Load and start audio if available
        if self.audio_manager.audio_available:
            self.audio_manager.load_audio("main_show.mp3")
            self.audio_manager.play()
    
    def on_draw(self):
        """Render the screen."""
        self.clear()
        
        # Update sprite scales in case window was resized
        self.scene_manager.update_scales()
        
        # Draw the current scene
        self.scene_manager.draw()
    
    def on_update(self, delta_time):
        """Update the game state."""
        self.total_time += delta_time
        
        # Update scene animations
        self.scene_manager.update(delta_time)
        
        # Sync audio if needed
        if self.audio_manager.audio_available:
            self.audio_manager.update(delta_time)
            # Sync scene timing with audio position
            audio_time = self.audio_manager.get_position()
            if audio_time is not None:
                self.scene_manager.sync_to_audio(audio_time)
    
    def on_key_press(self, key, modifiers):
        """Handle keyboard input."""
        if key == arcade.key.ESCAPE:
            arcade.close_window()
        elif key == arcade.key.SPACE:
            # Toggle play/pause
            if self.audio_manager.audio_available:
                self.audio_manager.toggle_pause()
        elif key == arcade.key.R:
            # Reset/restart
            self.scene_manager.reset()
            if self.audio_manager.audio_available:
                self.audio_manager.restart()


def main():
    """Main function to run the application."""
    window = LightShowWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
