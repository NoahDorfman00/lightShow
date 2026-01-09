"""
Scene management system for organizing and playing animation sequences.
"""
import json
import os
from typing import Dict, List, Optional, Callable
from config import SCENES_DIR, WINDOW_WIDTH, WINDOW_HEIGHT, to_screen_x, to_screen_y
from sprite_manager import SpriteManager, LightSprite


class AnimationKeyframe:
    """Represents a single keyframe in an animation sequence."""
    
    def __init__(self, time: float, action: str, target: str, value: any, **kwargs):
        self.time = time  # Time in seconds from scene start
        self.action = action  # e.g., "turn_on", "turn_off", "move_part"
        self.target = target  # Sprite name or part name
        self.value = value  # Action value
        self.kwargs = kwargs  # Additional parameters
    
    def execute(self, sprite_manager: SpriteManager):
        """Execute this keyframe's action."""
        # Handle move_part action first (requires part reference format)
        if self.action == "move_part":
            # Target format: "sprite_name:part_name"
            if ":" in self.target:
                sprite_name, part_name = self.target.split(":", 1)
                sprite = sprite_manager.get_sprite(sprite_name)
                
                if sprite:
                    if isinstance(self.value, dict):
                        positions = self.value.get("positions", [])
                        if positions:
                            # Cycle through the positions
                            sprite.cycle_part_position(part_name, positions)
            return
        
        sprite = sprite_manager.get_sprite(self.target)
        
        if sprite is None:
            # Try as part reference (format: "sprite_name:part_name")
            if ":" in self.target:
                sprite_name, part_name = self.target.split(":", 1)
                sprite = sprite_manager.get_sprite(sprite_name)
                if sprite and part_name in sprite.parts:
                    if self.action == "turn_on":
                        sprite.set_part_state(part_name, True)
                    elif self.action == "turn_off":
                        sprite.set_part_state(part_name, False)
            return
        
        if self.action == "turn_on":
            if hasattr(self.value, '__iter__') and not isinstance(self.value, str):
                # Value is a list of parts
                for part in self.value:
                    sprite.set_part_state(part, True)
            else:
                # Turn on all bulbs first
                sprite.set_all_bulbs(True)
                # Then restore part positions if they're defined (only parts with positions)
                # This ensures parts with multiple positions maintain their correct current position
                for part_name in sprite.part_positions.keys():
                    if part_name in sprite.current_part_positions:
                        current_pos = sprite.current_part_positions[part_name]
                        sprite.move_part_to_position(part_name, current_pos)
        
        elif self.action == "turn_off":
            if hasattr(self.value, '__iter__') and not isinstance(self.value, str):
                for part in self.value:
                    sprite.set_part_state(part, False)
            else:
                sprite.set_all_bulbs(False)
        
        elif self.action == "set_visible":
            sprite.visible = bool(self.value)


class Scene:
    """Represents a single scene in the light show."""
    
    def __init__(self, scene_name: str):
        self.scene_name = scene_name
        self.duration = 0.0  # Scene duration in seconds
        self.keyframes: List[AnimationKeyframe] = []
        self.played_keyframes: set = set()
        self.start_time = 0.0
        self.current_time = 0.0
    
    def add_keyframe(self, keyframe: AnimationKeyframe):
        """Add a keyframe to the scene."""
        self.keyframes.append(keyframe)
        # Update duration if needed
        if keyframe.time > self.duration:
            self.duration = keyframe.time
    
    def reset(self):
        """Reset the scene to the beginning."""
        self.current_time = 0.0
        self.played_keyframes.clear()
    
    def update(self, delta_time: float, sprite_manager: SpriteManager, audio_time: Optional[float] = None):
        """Update the scene and execute keyframes."""
        # Use audio time if available, otherwise use internal timing
        if audio_time is not None:
            self.current_time = audio_time - self.start_time
        else:
            self.current_time += delta_time
        
        # Execute keyframes that should trigger at this time
        for i, keyframe in enumerate(self.keyframes):
            if i not in self.played_keyframes and self.current_time >= keyframe.time:
                keyframe.execute(sprite_manager)
                self.played_keyframes.add(i)
    
    def is_complete(self) -> bool:
        """Check if the scene has completed."""
        return self.current_time >= self.duration


class SceneManager:
    """Manages scenes and orchestrates the light show sequence."""
    
    def __init__(self):
        self.sprite_manager = SpriteManager()
        self.scenes: List[Scene] = []
        self.current_scene_index = 0
        self.total_time = 0.0
        self.audio_time = None
    
    def load_scene_from_json(self, filename: str):
        """Load a scene definition from a JSON file."""
        filepath = os.path.join(SCENES_DIR, filename)
        
        if not os.path.exists(filepath):
            print(f"Warning: Scene file not found: {filepath}")
            return
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        scene_name = data.get("name", "unnamed_scene")
        scene = Scene(scene_name)
        scene.start_time = data.get("start_time", 0.0)
        
        # Load sprites for this scene
        sprites = data.get("sprites", [])
        for sprite_data in sprites:
            name = sprite_data.get("name")
            x = sprite_data.get("x", 0)
            y = sprite_data.get("y", 0)
            
            # Support both absolute and relative coordinates
            # If x/y are between 0-1, treat as relative (0.0-1.0)
            # Otherwise, treat as absolute pixels
            if 0 <= x <= 1 and 0 <= y <= 1:
                # Relative coordinates - convert to screen coordinates
                abs_x = to_screen_x(x)
                abs_y = to_screen_y(y)
            else:
                # Absolute coordinates (legacy support)
                abs_x = x
                abs_y = y
            
            sprite = self.sprite_manager.add_sprite(name, (abs_x, abs_y))
            
            # Define parts if specified
            parts = sprite_data.get("parts", {})
            for part_name, bulb_indices in parts.items():
                sprite.define_part(part_name, bulb_indices)
                # Default position uses the same indices as the part
                sprite.define_part_position(part_name, "default", bulb_indices)
            
            # Define part positions if specified (for moving parts)
            part_positions = sprite_data.get("part_positions", {})
            for part_name, positions_dict in part_positions.items():
                for position_name, bulb_indices in positions_dict.items():
                    sprite.define_part_position(part_name, position_name, bulb_indices)
            
            # Initial state
            visible = sprite_data.get("visible", False)
            sprite.visible = visible
            
            # Set initial part positions AFTER setting visibility
            # This ensures parts start in the correct position
            initial_part_positions = sprite_data.get("initial_part_positions", {})
            for part_name, position_name in initial_part_positions.items():
                if part_name in sprite.part_positions and position_name in sprite.part_positions[part_name]:
                    sprite.current_part_positions[part_name] = position_name
                    # Turn on the initial position (this will set up the bulbs correctly)
                    sprite.move_part_to_position(part_name, position_name)
        
        # Load keyframes
        keyframes = data.get("keyframes", [])
        for kf_data in keyframes:
            keyframe = AnimationKeyframe(
                time=kf_data.get("time", 0.0),
                action=kf_data.get("action", "turn_on"),
                target=kf_data.get("target", ""),
                value=kf_data.get("value", True),
                **kf_data.get("params", {})
            )
            scene.add_keyframe(keyframe)
        
        self.scenes.append(scene)
    
    def setup(self):
        """Initialize the scene manager."""
        # Create scenes directory if it doesn't exist
        os.makedirs(SCENES_DIR, exist_ok=True)
        
        # Load default scene if exists
        default_scene_file = os.path.join(SCENES_DIR, "scene_01.json")
        if os.path.exists(default_scene_file):
            self.load_scene_from_json("scene_01.json")
        else:
            # Create a simple test scene
            self._create_test_scene()
    
    def _create_test_scene(self):
        """Create a simple test scene for development."""
        scene = Scene("test_scene")
        
        # Add a test sprite
        sprite = self.sprite_manager.add_sprite("test_snowflake", (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        
        # Add some test bulbs
        for i in range(5):
            sprite.add_bulb(i * 10, 0)
        
        # Add test keyframes
        scene.add_keyframe(AnimationKeyframe(0.0, "turn_on", "test_snowflake", True))
        scene.add_keyframe(AnimationKeyframe(2.0, "turn_off", "test_snowflake", True))
        scene.add_keyframe(AnimationKeyframe(4.0, "turn_on", "test_snowflake", True))
        
        self.scenes.append(scene)
    
    def draw(self):
        """Draw the current scene."""
        self.sprite_manager.draw_all()
    
    def update(self, delta_time: float):
        """Update the current scene."""
        if not self.scenes:
            return
        
        current_scene = self.scenes[self.current_scene_index]
        current_scene.update(delta_time, self.sprite_manager, self.audio_time)
        
        # Move to next scene if current is complete
        if current_scene.is_complete():
            self.current_scene_index = (self.current_scene_index + 1) % len(self.scenes)
            if self.current_scene_index == 0:
                # Reset all scenes when looping
                for scene in self.scenes:
                    scene.reset()
        
        self.total_time += delta_time
    
    def sync_to_audio(self, audio_time: float):
        """Synchronize scene timing with audio playback."""
        self.audio_time = audio_time
    
    def reset(self):
        """Reset all scenes to the beginning."""
        self.current_scene_index = 0
        self.total_time = 0.0
        self.audio_time = None
        for scene in self.scenes:
            scene.reset()
    
    def update_scales(self):
        """Update all sprite scales (call when window size changes)."""
        for sprite in self.sprite_manager.sprites.values():
            sprite.update_scale()
