"""
Audio management for synchronizing music and narration with the light show.
"""
import os
from typing import Optional
from config import AUDIO_DIR, AUDIO_ENABLED, AUDIO_VOLUME


class AudioManager:
    """Manages audio playback and synchronization."""
    
    def __init__(self):
        self.audio_available = False
        self.current_audio = None
        self.audio_file = None
        self.is_playing = False
        self.is_paused = False
        self.position = 0.0
        self.length = 0.0
        
        # Try to initialize audio system
        if AUDIO_ENABLED:
            self._initialize_audio()
    
    def _initialize_audio(self):
        """Initialize the audio system."""
        try:
            # Python Arcade uses pygame for audio
            import pygame
            pygame.mixer.init()
            self.audio_available = True
        except Exception as e:
            print(f"Warning: Could not initialize audio: {e}")
            self.audio_available = False
    
    def load_audio(self, filename: str):
        """Load an audio file."""
        if not self.audio_available:
            return
        
        filepath = os.path.join(AUDIO_DIR, filename)
        
        if not os.path.exists(filepath):
            print(f"Warning: Audio file not found: {filepath}")
            return
        
        try:
            import arcade
            self.audio_file = filepath
            self.current_audio = arcade.Sound(filepath)
            # Get length if possible
            # Note: arcade.Sound doesn't directly provide length, 
            # we may need to track this differently
        except Exception as e:
            print(f"Error loading audio: {e}")
            self.audio_available = False
    
    def play(self, loop: bool = True):
        """Play the loaded audio."""
        if not self.audio_available or self.current_audio is None:
            return
        
        try:
            if self.is_paused:
                # Resume playback (arcade doesn't have pause, so we restart from position)
                self.current_audio.play(volume=AUDIO_VOLUME)
            else:
                self.current_audio.play(volume=AUDIO_VOLUME, loop=loop)
            self.is_playing = True
            self.is_paused = False
        except Exception as e:
            print(f"Error playing audio: {e}")
    
    def stop(self):
        """Stop audio playback."""
        if self.current_audio and self.is_playing:
            self.current_audio.stop()
            self.is_playing = False
            self.position = 0.0
    
    def pause(self):
        """Pause audio playback."""
        if self.current_audio and self.is_playing:
            # Note: arcade.Sound doesn't have native pause
            # We'll track pause state and handle it differently
            self.is_paused = True
            self.stop()
    
    def toggle_pause(self):
        """Toggle pause state."""
        if self.is_paused:
            self.play()
        else:
            self.pause()
    
    def restart(self):
        """Restart audio from the beginning."""
        self.stop()
        self.position = 0.0
        self.is_paused = False
        self.play()
    
    def get_position(self) -> Optional[float]:
        """Get current audio position in seconds."""
        if not self.audio_available or not self.is_playing:
            return None
        
        # Note: arcade.Sound doesn't provide direct position access
        # This is a limitation - for precise sync, you might need pygame directly
        # or track time manually
        if self.current_audio:
            # For now, return None - you may want to implement manual tracking
            # or use pygame.mixer directly for better control
            return None
        
        return self.position
    
    def update(self, delta_time: float):
        """Update audio manager state."""
        if self.is_playing and not self.is_paused:
            # Manually track position since arcade doesn't provide it
            # This is approximate
            self.position += delta_time
        elif self.is_paused:
            # Don't advance position when paused
            pass
