"""
Simple pixel art editor for creating light show sprites.
Save sprites directly to assets/sprites/ directory.
"""
import arcade
from arcade.gui import UIManager, UIInputText, UIFlatButton, UIOnClickEvent
import os
import sys
from PIL import Image, ImageDraw
import pyperclip
from config import ASSETS_DIR, SPRITES_DIR


class PixelEditorWindow(arcade.Window):
    """Pixel art editor window."""
    
    def __init__(self):
        # Editor settings
        self.grid_size = 32  # Canvas size in pixels
        self.cell_size = 20  # Size of each pixel on screen
        self.canvas_width = self.grid_size * self.cell_size
        self.canvas_height = self.grid_size * self.cell_size
        
        # Window size: canvas + UI panels (wider to fit all UI elements)
        window_width = self.canvas_width + 350  # Increased from 250 to fit Apply button
        window_height = self.canvas_height + 100
        
        super().__init__(window_width, window_height, "Pixel Art Editor - Light Show Sprites")
        
        # Canvas data (grid of colors)
        # (0, 0, 0) = black/empty pixel, (r, g, b) = colored pixel
        self.canvas = [[(0, 0, 0) for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        
        # Color palette
        self.colors = [
            (255, 255, 255),  # White
            (255, 0, 0),      # Red
            (0, 255, 0),      # Green
            (0, 0, 255),      # Blue
            (255, 255, 0),    # Yellow
            (255, 0, 255),    # Magenta
            (0, 255, 255),    # Cyan
            (255, 165, 0),    # Orange
            (128, 128, 128),  # Gray
            (0, 0, 0),        # Black (erase)
        ]
        
        self.selected_color = (255, 255, 255)  # White by default
        
        # UI state
        self.canvas_x = 10
        self.canvas_y = 90
        # Move palette and UI to far right, with more space from canvas
        self.palette_x = self.canvas_width + 80  # Increased spacing to keep UI off canvas
        self.palette_y = window_height - 40  # More space from top
        
        # Drawing state
        self.drawing = False
        
        # Current sprite name (can be set via command line or loaded)
        if len(sys.argv) > 1:
            self.sprite_name = sys.argv[1].replace('.png', '')  # Remove extension if present
            self.load_sprite_on_start = True
        else:
            self.sprite_name = "new_sprite"
            self.load_sprite_on_start = False
        
        self.hex_color_input = ""  # For hex color input
        self.show_indices = True  # Toggle for showing pixel indices
        
        # Pixel selection for parts
        self.selected_pixels = set()  # Set of (row, col) tuples
        self.selection_mode = False  # True when Shift is held
        
        # UI Manager for text inputs
        self.ui_manager = UIManager()
        self.ui_manager.enable()
        
        # Custom text input fields (replacing Arcade's UIInputText to avoid double input bug)
        self.sprite_name_input_text = ""  # Text content
        self.sprite_name_input_focused = False
        self.sprite_name_input_pos = None  # (x, y, width, height)
        
        self.hex_color_input_text = ""  # Text content
        self.hex_color_input_focused = False
        self.hex_color_input_pos = None  # (x, y, width, height)
        
        # Cursor state
        self.cursor_position = 0  # Position in focused input
        self.cursor_blink_timer = 0.0
        self.cursor_visible = True
        
        # Cache for index Text objects to improve performance
        self.index_text_cache = {}  # {index_str: (shadow_text, main_text)}
        self.cursor_blink_rate = 0.5
        
        # Text objects for better performance (created in setup)
        self.title_text = None
        self.controls_text = None
        self.current_text = None
        self.sprite_name_label = None
        self.hex_color_label = None
        self.saved_text = None
        
        # Saved message timer
        self.saved_timer = 0.0
        
        # Ensure sprites directory exists
        os.makedirs(SPRITES_DIR, exist_ok=True)
    
    def setup(self):
        """Set up the editor."""
        arcade.set_background_color((40, 40, 40))
        
        # Load sprite if provided via command line
        if self.load_sprite_on_start:
            self._load_sprite_image(self.sprite_name)
            # Update sprite name input with loaded name
            if self.sprite_name_input:
                self.sprite_name_input.text = self.sprite_name
        
        controls_y = 30
        palette_start_y = self.palette_y - 50  # More space below title
        
        # Create text objects (better performance)
        self.title_text = arcade.Text(
            "Color Palette",
            self.palette_x, self.palette_y,
            arcade.color.WHITE, 14, bold=True
        )
        # Create buttons (no controls text needed)
        button_width = 100
        button_height = 35
        button_y = controls_y + 20
        
        # Selection mode toggle button
        select_mode_button = UIFlatButton(
            x=self.canvas_x,
            y=button_y + button_height + 10,
            width=button_width,
            height=button_height,
            text="Sel Mode (Shift)"
        )
        select_mode_button.on_click = self._on_toggle_selection_mode_click
        self.ui_manager.add(select_mode_button)
        
        # Clear selection button
        clear_selection_button = UIFlatButton(
            x=self.canvas_x + button_width + 10,
            y=button_y + button_height + 10,
            width=button_width,
            height=button_height,
            text="Clear Sel"
        )
        clear_selection_button.on_click = self._on_clear_selection_click
        self.ui_manager.add(clear_selection_button)
        
        # Copy indices button
        copy_indices_button = UIFlatButton(
            x=self.canvas_x + (button_width + 10) * 2,
            y=button_y + button_height + 10,
            width=button_width,
            height=button_height,
            text="Copy IDs"
        )
        copy_indices_button.on_click = self._on_copy_indices_click
        self.ui_manager.add(copy_indices_button)
        
        # Clear button
        clear_button = UIFlatButton(
            x=self.canvas_x,
            y=button_y,
            width=button_width,
            height=button_height,
            text="Clear"
        )
        clear_button.on_click = self._on_clear_click
        self.ui_manager.add(clear_button)
        
        # Save button
        save_button = UIFlatButton(
            x=self.canvas_x + button_width + 10,
            y=button_y,
            width=button_width,
            height=button_height,
            text="Save"
        )
        save_button.on_click = self._on_save_click
        self.ui_manager.add(save_button)
        
        # Load button
        load_button = UIFlatButton(
            x=self.canvas_x + (button_width + 10) * 2,
            y=button_y,
            width=button_width,
            height=button_height,
            text="Load"
        )
        load_button.on_click = self._on_load_click
        self.ui_manager.add(load_button)
        
        # Exit button
        exit_button = UIFlatButton(
            x=self.canvas_x + (button_width + 10) * 3,
            y=button_y,
            width=button_width,
            height=button_height,
            text="Exit"
        )
        exit_button.on_click = self._on_exit_click
        self.ui_manager.add(exit_button)
        
        # Toggle indices button
        indices_button = UIFlatButton(
            x=self.canvas_x + (button_width + 10) * 4,
            y=button_y,
            width=button_width,
            height=button_height,
            text="Hide IDs"
        )
        indices_button.on_click = self._on_toggle_indices_click
        self.ui_manager.add(indices_button)
        
        # Flip vertically button (for fixing upside-down sprites)
        flip_button = UIFlatButton(
            x=self.canvas_x,
            y=button_y - button_height - 10,
            width=button_width,
            height=button_height,
            text="Flip Vert"
        )
        flip_button.on_click = self._on_flip_vertical_click
        self.ui_manager.add(flip_button)
        # Increased spacing: 140 pixels between sections (was 100)
        # Current color section - text and box on same line
        current_y = palette_start_y - 140
        self.current_text = arcade.Text(
            "Current:",
            self.palette_x, current_y,
            arcade.color.WHITE, 12
        )
        
        # Increased spacing: 180 pixels between current and sprite name
        sprite_name_label_y = palette_start_y - 200
        self.sprite_name_label = arcade.Text(
            "Sprite Name:",
            self.palette_x, sprite_name_label_y,
            arcade.color.WHITE, 12
        )
        # Hex color label
        hex_color_y = palette_start_y - 240
        self.hex_color_label = arcade.Text(
            "Hex Color:",
            self.palette_x, hex_color_y,
            arcade.color.WHITE, 12
        )
        
        # Create UI text input widgets
        input_width = 150
        input_height = 25
        
        # Sprite name input - custom implementation
        sprite_name_x = self.palette_x + 90
        sprite_name_y = sprite_name_label_y - 12
        self.sprite_name_input_text = self.sprite_name
        self.sprite_name_input_pos = (sprite_name_x, sprite_name_y, input_width, input_height)
        
        # Hex color input - custom implementation
        hex_input_width = 110  # Slightly wider to accommodate #
        hex_input_x = self.palette_x + 90
        hex_input_y = hex_color_y - 12
        self.hex_color_input_text = ""
        self.hex_color_input_pos = (hex_input_x, hex_input_y, hex_input_width, input_height)
        
        # Add "Apply" button next to hex color input
        apply_color_button = UIFlatButton(
            x=hex_input_x + hex_input_width + 10,
            y=hex_input_y,
            width=60,
            height=input_height,
            text="Apply"
        )
        apply_color_button.on_click = self._on_apply_color_click
        self.ui_manager.add(apply_color_button)
    
    def on_draw(self):
        """Draw everything."""
        self.clear()
        
        # Draw canvas background
        arcade.draw_lrbt_rectangle_filled(
            self.canvas_x,
            self.canvas_x + self.canvas_width,
            self.canvas_y,
            self.canvas_y + self.canvas_height,
            (20, 20, 20)
        )
        
        # Draw grid lines
        for i in range(self.grid_size + 1):
            # Vertical lines
            x = self.canvas_x + i * self.cell_size
            arcade.draw_line(
                x, self.canvas_y,
                x, self.canvas_y + self.canvas_height,
                (50, 50, 50), 1
            )
            # Horizontal lines
            y = self.canvas_y + i * self.cell_size
            arcade.draw_line(
                self.canvas_x, y,
                self.canvas_x + self.canvas_width, y,
                (50, 50, 50), 1
            )
        
        # Draw canvas pixels
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                color = self.canvas[row][col]
                x = self.canvas_x + col * self.cell_size + self.cell_size // 2
                y = self.canvas_y + (self.grid_size - 1 - row) * self.cell_size + self.cell_size // 2
                size = self.cell_size - 1
                
                # Highlight selected pixels with yellow outline
                if (row, col) in self.selected_pixels:
                    arcade.draw_lrbt_rectangle_outline(
                        x - size // 2,
                        x + size // 2,
                        y - size // 2,
                        y + size // 2,
                        arcade.color.YELLOW, 3
                    )
                
                # Draw pixel (all pixels have a color, including black)
                arcade.draw_lrbt_rectangle_filled(
                    x - size // 2,
                    x + size // 2,
                    y - size // 2,
                    y + size // 2,
                    color
                )
                
                # Draw index number if enabled (show for all pixels, even black ones)
                # Only show on colored pixels to reduce draw calls (you can change this if needed)
                if self.show_indices and color != (0, 0, 0):
                    # Calculate index using coordinate-based system: row * width + col
                    pixel_index = self._get_pixel_index(row, col)
                    index_str = str(pixel_index)
                    
                    # Get or create cached Text objects for this index
                    if index_str not in self.index_text_cache:
                        # Create a single shadow text (black) for simple outline
                        shadow_text = arcade.Text(
                            index_str,
                            0, 0,
                            (0, 0, 0),  # Black shadow
                            font_size=8,
                            bold=True,
                            anchor_x="center",
                            anchor_y="center"
                        )
                        # Create main text (white)
                        main_text = arcade.Text(
                            index_str,
                            0, 0,
                            (255, 255, 255),  # White
                            font_size=8,
                            bold=True,
                            anchor_x="center",
                            anchor_y="center"
                        )
                        self.index_text_cache[index_str] = (shadow_text, main_text)
                    
                    shadow_text, main_text = self.index_text_cache[index_str]
                    
                    # Calculate position (centered in cell)
                    text_x = x
                    text_y = y - 4  # Slightly above center for better visibility
                    
                    # Draw simple shadow (single offset) for better performance
                    shadow_text.position = (text_x + 1, text_y - 1)
                    shadow_text.draw()
                    
                    # Draw main text on top
                    main_text.position = (text_x, text_y)
                    main_text.draw()
        
        # Draw eyedropper hint (below canvas)
        hint_y = self.canvas_y - 25
        arcade.draw_text(
            "Right-click or Alt+Click to pick color",
            self.canvas_x, hint_y,
            arcade.color.GRAY, 10
        )
        
        # Draw selected indices array display (below hex color input)
        if self.selected_pixels:
            # Get sorted list of indices for selected pixels
            selected_indices = sorted([self._get_pixel_index(row, col) for row, col in self.selected_pixels])
            indices_str = "[" + ", ".join(str(idx) for idx in selected_indices) + "]"
            
            # Position below hex color input (hex_color_y was ~240 below palette_start_y)
            palette_start_y = self.palette_y - 50
            hex_color_y = palette_start_y - 240
            selection_label_y = hex_color_y - 50
            
            arcade.draw_text(
                "Selected Indices:",
                self.palette_x, selection_label_y,
                arcade.color.WHITE, 12
            )
            
            # Draw the array (wrap if needed)
            array_text_y = selection_label_y - 20
            # Split into chunks if too long
            max_chars = 35
            if len(indices_str) > max_chars:
                # Show first part
                arcade.draw_text(
                    indices_str[:max_chars] + "...",
                    self.palette_x, array_text_y,
                    arcade.color.YELLOW, 11, bold=True
                )
            else:
                arcade.draw_text(
                    indices_str,
                    self.palette_x, array_text_y,
                    arcade.color.YELLOW, 11, bold=True
                )
        
        # Draw color palette (using text object for better performance)
        palette_start_y = self.palette_y - 50  # Match setup spacing
        if self.title_text:
            self.title_text.draw()
        for i, color in enumerate(self.colors):
            row = i // 5
            col = i % 5
            x = self.palette_x + col * 40
            y = palette_start_y - row * 40
            
            # Draw color box
            size = 30
            half_size = size // 2
            arcade.draw_lrbt_rectangle_filled(
                x - half_size, x + half_size,
                y - half_size, y + half_size,
                color
            )
            arcade.draw_lrbt_rectangle_outline(
                x - half_size, x + half_size,
                y - half_size, y + half_size,
                (100, 100, 100), 1
            )
            
            # Highlight selected color
            if color == self.selected_color:
                arcade.draw_lrbt_rectangle_outline(
                    x - half_size - 2, x + half_size + 2,
                    y - half_size - 2, y + half_size + 2,
                    (255, 255, 0), 2
                )
        
        # Draw current color indicator (aligned with "Current:" text)
        if self.current_text:
            self.current_text.draw()
        current_y = palette_start_y - 140
        indicator_x = self.palette_x + 70  # Aligned right after "Current:" text
        indicator_y = current_y  # Same Y as text for alignment
        indicator_size = 30
        half_indicator = indicator_size // 2
        arcade.draw_lrbt_rectangle_filled(
            indicator_x - half_indicator,
            indicator_x + half_indicator,
            indicator_y - half_indicator,
            indicator_y + half_indicator,
            self.selected_color
        )
        arcade.draw_lrbt_rectangle_outline(
            indicator_x - half_indicator,
            indicator_x + half_indicator,
            indicator_y - half_indicator,
            indicator_y + half_indicator,
            (200, 200, 200), 2
        )
        
        # Buttons are drawn by UI manager
        
        # Draw sprite name label
        if self.sprite_name_label:
            self.sprite_name_label.draw()
        
        # Draw hex color label
        if self.hex_color_label:
            self.hex_color_label.draw()
        
        # Draw custom text input boxes
        self._draw_text_inputs()
        
        # Draw UI widgets (buttons)
        self.ui_manager.draw()
        
        # Draw saved confirmation
        if self.saved_text:
            self.saved_text.draw()
    
    def _draw_text_inputs(self):
        """Draw custom text input boxes."""
        font_size = 14
        padding = 4
        
        # Draw sprite name input
        if self.sprite_name_input_pos:
            x, y, width, height = self.sprite_name_input_pos
            bottom = y
            top = y + height
            
            # Draw background box
            arcade.draw_lrbt_rectangle_filled(
                x, x + width, bottom, top,
                (30, 30, 30)  # Dark gray background
            )
            
            # Draw border (yellow if focused)
            border_color = arcade.color.YELLOW if self.sprite_name_input_focused else (100, 100, 100)
            arcade.draw_lrbt_rectangle_outline(
                x, x + width, bottom, top,
                border_color, 2
            )
            
            # Draw text
            text = self.sprite_name_input_text
            arcade.draw_text(
                text,
                x + padding,
                y + 6,  # Vertical center
                arcade.color.YELLOW,
                font_size
            )
            
            # Draw cursor if focused and visible
            if self.sprite_name_input_focused and self.cursor_visible:
                # Calculate cursor position by creating a temporary Text object
                cursor_text = text[:self.cursor_position]
                if cursor_text:
                    temp_text = arcade.Text(cursor_text, 0, 0, arcade.color.WHITE, font_size)
                    cursor_x = x + padding + temp_text.content_width
                else:
                    cursor_x = x + padding
                arcade.draw_line(
                    cursor_x, bottom + 4,
                    cursor_x, top - 4,
                    arcade.color.WHITE, 2
                )
        
        # Draw hex color input
        if self.hex_color_input_pos:
            x, y, width, height = self.hex_color_input_pos
            bottom = y
            top = y + height
            
            # Draw background box
            arcade.draw_lrbt_rectangle_filled(
                x, x + width, bottom, top,
                (30, 30, 30)  # Dark gray background
            )
            
            # Draw border (cyan if focused)
            border_color = arcade.color.CYAN if self.hex_color_input_focused else (100, 100, 100)
            arcade.draw_lrbt_rectangle_outline(
                x, x + width, bottom, top,
                border_color, 2
            )
            
            # Draw text
            text = self.hex_color_input_text
            arcade.draw_text(
                text,
                x + padding,
                y + 6,  # Vertical center
                arcade.color.CYAN,
                font_size
            )
            
            # Draw cursor if focused and visible
            if self.hex_color_input_focused and self.cursor_visible:
                # Calculate cursor position by creating a temporary Text object
                cursor_text = text[:self.cursor_position]
                if cursor_text:
                    temp_text = arcade.Text(cursor_text, 0, 0, arcade.color.WHITE, font_size)
                    cursor_x = x + padding + temp_text.content_width
                else:
                    cursor_x = x + padding
                arcade.draw_line(
                    cursor_x, bottom + 4,
                    cursor_x, top - 4,
                    arcade.color.WHITE, 2
                )
    
    def _set_cursor_position_from_x(self, x, is_sprite_name):
        """Set cursor position based on click x coordinate."""
        font_size = 14
        padding = 4
        
        if is_sprite_name and self.sprite_name_input_pos:
            input_x, _, _, _ = self.sprite_name_input_pos
            text = self.sprite_name_input_text
            click_offset = x - input_x - padding
            
            # Find character position
            pos = 0
            for i in range(len(text) + 1):
                if i == 0:
                    text_width = 0
                else:
                    # Use Text object to get width
                    temp_text = arcade.Text(text[:i], 0, 0, arcade.color.WHITE, font_size)
                    text_width = temp_text.content_width
                
                if text_width >= click_offset:
                    pos = i
                    break
                pos = i
            
            self.cursor_position = pos
        elif not is_sprite_name and self.hex_color_input_pos:
            input_x, _, _, _ = self.hex_color_input_pos
            text = self.hex_color_input_text
            click_offset = x - input_x - padding
            
            # Find character position
            pos = 0
            for i in range(len(text) + 1):
                if i == 0:
                    text_width = 0
                else:
                    # Use Text object to get width
                    temp_text = arcade.Text(text[:i], 0, 0, arcade.color.WHITE, font_size)
                    text_width = temp_text.content_width
                
                if text_width >= click_offset:
                    pos = i
                    break
                pos = i
            
            self.cursor_position = pos
    
    def _get_canvas_cell(self, x, y):
        """Convert screen coordinates to canvas grid cell."""
        # Check if click is in canvas area
        if (self.canvas_x <= x <= self.canvas_x + self.canvas_width and
            self.canvas_y <= y <= self.canvas_y + self.canvas_height):
            
            # Convert to grid coordinates
            col = int((x - self.canvas_x) / self.cell_size)
            row = int((y - self.canvas_y) / self.cell_size)
            
            # Flip row (y-axis)
            row = self.grid_size - 1 - row
            
            # Validate bounds
            if 0 <= row < self.grid_size and 0 <= col < self.grid_size:
                return row, col
        return None, None
    
    def _get_pixel_index(self, row, col):
        """Calculate the pixel index for a given row/col position.
        Uses coordinate-based indexing: index = row * grid_size + col
        This ensures stable indices regardless of pixel color.
        Every pixel position has a fixed index (0 to grid_size^2 - 1).
        
        Example for 32x32 grid:
        - Row 0, Col 0 = index 0
        - Row 0, Col 1 = index 1
        - Row 0, Col 31 = index 31
        - Row 1, Col 0 = index 32
        - Row 1, Col 1 = index 33
        - Row 31, Col 31 = index 1023
        """
        # Coordinate-based index: row * width + col
        index = row * self.grid_size + col
        return index
    
    def _get_palette_color(self, x, y):
        """Check if click is on color palette."""
        palette_start_y = self.palette_y - 50  # Match spacing
        for i, color in enumerate(self.colors):
            row = i // 5
            col = i % 5
            box_x = self.palette_x + col * 40
            box_y = palette_start_y - row * 40
            
            if (box_x - 15 <= x <= box_x + 15 and
                box_y - 15 <= y <= box_y + 15):
                return color
        return None
    
    def _update_focused_input(self):
        """Update which input is currently focused."""
        # Check UI manager's focused widget using multiple methods
        try:
            focused = None
            
            # Method 1: Check public property
            if hasattr(self.ui_manager, 'focused_widget'):
                focused = self.ui_manager.focused_widget
            
            # Method 2: Check private attribute (common in Arcade)
            if focused is None and hasattr(self.ui_manager, '_focused_widget'):
                focused = getattr(self.ui_manager, '_focused_widget', None)
            
            # Method 3: Check for _focused_element
            if focused is None and hasattr(self.ui_manager, '_focused_element'):
                focused = getattr(self.ui_manager, '_focused_element', None)
            
            # Method 4: Check widget's internal state
            # UIInputText might store focus in different places
            if focused is None:
                try:
                    # Check sprite name input
                    if self.sprite_name_input:
                        if (hasattr(self.sprite_name_input, '_active') and 
                            getattr(self.sprite_name_input, '_active', False)):
                            focused = self.sprite_name_input
                        elif (hasattr(self.sprite_name_input, 'active') and 
                              getattr(self.sprite_name_input, 'active', False)):
                            focused = self.sprite_name_input
                        elif (hasattr(self.sprite_name_input, 'focused') and 
                              getattr(self.sprite_name_input, 'focused', False)):
                            focused = self.sprite_name_input
                    
                    # Check hex color input
                    if focused is None and self.hex_color_input_widget:
                        if (hasattr(self.hex_color_input_widget, '_active') and 
                            getattr(self.hex_color_input_widget, '_active', False)):
                            focused = self.hex_color_input_widget
                        elif (hasattr(self.hex_color_input_widget, 'active') and 
                              getattr(self.hex_color_input_widget, 'active', False)):
                            focused = self.hex_color_input_widget
                        elif (hasattr(self.hex_color_input_widget, 'focused') and 
                              getattr(self.hex_color_input_widget, 'focused', False)):
                            focused = self.hex_color_input_widget
                except:
                    pass
            
            # Update focused_input
            if focused == self.sprite_name_input:
                self.focused_input = self.sprite_name_input
            elif focused == self.hex_color_input_widget:
                self.focused_input = self.hex_color_input_widget
        except Exception:
            # Silently fail - focus detection is best effort
            pass
    
    def _load_sprite_image(self, sprite_name):
        """Load a sprite image and populate the canvas."""
        sprite_path = os.path.join(SPRITES_DIR, f"{sprite_name}.png")
        
        if not os.path.exists(sprite_path):
            print(f"Warning: Sprite file not found: {sprite_path}")
            return
        
        try:
            img = Image.open(sprite_path)
            width, height = img.size
            
            # Resize if needed (should match grid_size)
            if width != self.grid_size or height != self.grid_size:
                img = img.resize((self.grid_size, self.grid_size), Image.NEAREST)
            
            pixels = img.load()
            
            # Clear canvas first (all black)
            self.canvas = [[(0, 0, 0) for _ in range(self.grid_size)] for _ in range(self.grid_size)]
            
            # Load pixels into canvas (no flip needed - saved right-side up)
            for y in range(height):
                for x in range(width):
                    pixel = pixels[x, y]
                    if isinstance(pixel, tuple):
                        if len(pixel) >= 3:
                            r, g, b = pixel[0], pixel[1], pixel[2]
                            # Map directly: image y = canvas row (no flip)
                            canvas_row = y
                            canvas_col = x
                            # Set pixel color (including black)
                            self.canvas[canvas_row][canvas_col] = (r, g, b)
            
            img.close()
            print(f"Loaded sprite: {sprite_name}")
            
        except Exception as e:
            print(f"Error loading sprite: {e}")
    
    def _on_load_click(self, event: UIOnClickEvent):
        """Handle load button click - prompt for sprite name."""
        # Simple approach: use sprite name from input field
        # User types the sprite name and clicks Load
        sprite_name = self.sprite_name_input_text.strip()
        if sprite_name:
            self._load_sprite_image(sprite_name)
    
    def _on_toggle_indices_click(self, event: UIOnClickEvent):
        """Toggle showing pixel indices."""
        self.show_indices = not self.show_indices
        # Update button text (need to find the button and update it)
        # For now, just toggle - button text won't update dynamically
    
    def _on_apply_color_click(self, event: UIOnClickEvent):
        """Handle apply color button click."""
        self._apply_hex_color()
    
    def _on_toggle_selection_mode_click(self, event: UIOnClickEvent):
        """Toggle selection mode on/off."""
        self.selection_mode = not self.selection_mode
    
    def _on_clear_selection_click(self, event: UIOnClickEvent):
        """Clear all selected pixels."""
        self.selected_pixels.clear()
    
    def _on_copy_indices_click(self, event: UIOnClickEvent):
        """Copy selected indices array to clipboard."""
        if not self.selected_pixels:
            return
        
        # Get sorted list of indices
        selected_indices = sorted([self._get_pixel_index(row, col) for row, col in self.selected_pixels])
        indices_str = "[" + ", ".join(str(idx) for idx in selected_indices) + "]"
        
        # Copy to clipboard
        try:
            pyperclip.copy(indices_str)
            print(f"Copied to clipboard: {indices_str}")
        except Exception as e:
            print(f"Failed to copy to clipboard: {e}")
    
    def _on_flip_vertical_click(self, event: UIOnClickEvent):
        """Flip the canvas vertically."""
        # Create a new canvas with flipped rows
        new_canvas = [[(0, 0, 0) for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                # Flip: row 0 becomes row grid_size-1, row 1 becomes row grid_size-2, etc.
                flipped_row = self.grid_size - 1 - row
                new_canvas[flipped_row][col] = self.canvas[row][col]
        
        # Replace canvas
        self.canvas = new_canvas
        
        # Clear selection since indices have changed
        self.selected_pixels.clear()
        
        print("Canvas flipped vertically")
    
    def on_mouse_press(self, x, y, button, modifiers):
        """Handle mouse clicks."""
        # Let UI manager handle clicks first (for buttons)
        self.ui_manager.on_mouse_press(x, y, button, modifiers)
        
        # Check if clicking on text inputs
        if self.sprite_name_input_pos:
            sx, sy, sw, sh = self.sprite_name_input_pos
            if (sx <= x <= sx + sw and sy - sh/2 <= y <= sy + sh/2):
                self.sprite_name_input_focused = True
                self.hex_color_input_focused = False
                # Set cursor position based on click
                self._set_cursor_position_from_x(x, is_sprite_name=True)
                return
        
        if self.hex_color_input_pos:
            hx, hy, hw, hh = self.hex_color_input_pos
            if (hx <= x <= hx + hw and hy - hh/2 <= y <= hy + hh/2):
                self.hex_color_input_focused = True
                self.sprite_name_input_focused = False
                # Set cursor position based on click
                self._set_cursor_position_from_x(x, is_sprite_name=False)
                return
        
        # If clicking elsewhere, unfocus both
        self.sprite_name_input_focused = False
        self.hex_color_input_focused = False
        
        # Check color palette
        color = self._get_palette_color(x, y)
        if color is not None:
            self.selected_color = color
            return
        
        # Check canvas
        row, col = self._get_canvas_cell(x, y)
        if row is not None:
            # Right click or Alt/Cmd+click: Eyedropper tool (pick color from pixel)
            if button == arcade.MOUSE_BUTTON_RIGHT or (modifiers & arcade.key.MOD_ALT) or (modifiers & arcade.key.MOD_COMMAND):
                pixel_color = self.canvas[row][col]
                if pixel_color != (0, 0, 0):  # Only pick non-black colors (black is erase)
                    self.selected_color = pixel_color
                return
            
            # Check if Shift is held (selection mode) or selection mode is active
            if modifiers & arcade.key.MOD_SHIFT or self.selection_mode:
                # Toggle pixel selection
                if (row, col) in self.selected_pixels:
                    self.selected_pixels.remove((row, col))
                else:
                    self.selected_pixels.add((row, col))
            else:
                # Normal drawing mode
                self.drawing = True
                self.canvas[row][col] = self.selected_color
    
    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        """Handle mouse dragging."""
        # Let UI manager handle drags
        self.ui_manager.on_mouse_drag(x, y, dx, dy, buttons, modifiers)
        
        if self.drawing:
            row, col = self._get_canvas_cell(x, y)
            if row is not None:
                self.canvas[row][col] = self.selected_color
    
    def on_mouse_release(self, x, y, button, modifiers):
        """Handle mouse release."""
        self.drawing = False
    
    def on_update(self, delta_time: float):
        """Update the game state."""
        # Update UI manager
        self.ui_manager.on_update(delta_time)
        
        # Update sprite name from custom input
        self.sprite_name = self.sprite_name_input_text
        
        # Update cursor blink
        self.cursor_blink_timer += delta_time
        if self.cursor_blink_timer >= self.cursor_blink_rate:
            self.cursor_visible = not self.cursor_visible
            self.cursor_blink_timer = 0.0
        
        # Clear saved message after 2 seconds
        if self.saved_text:
            self.saved_timer += delta_time
            if self.saved_timer > 2.0:
                self.saved_text = None
                self.saved_timer = 0.0
    
    def on_key_press(self, key, modifiers):
        """Handle keyboard input."""
        # Handle Enter key for hex color submission
        if key == arcade.key.ENTER or key == arcade.key.RETURN:
            if self.hex_color_input_focused:
                self._apply_hex_color()
                return
        
        # Handle paste (Ctrl+V / Cmd+V)
        if (key == arcade.key.V and 
            (modifiers & arcade.key.MOD_CTRL or modifiers & arcade.key.MOD_COMMAND)):
            if self._handle_paste():
                return
        
        # Handle copy (Ctrl+C / Cmd+C)
        if (key == arcade.key.C and 
            (modifiers & arcade.key.MOD_CTRL or modifiers & arcade.key.MOD_COMMAND)):
            try:
                import pyperclip
                if self.sprite_name_input_focused:
                    pyperclip.copy(self.sprite_name_input_text)
                elif self.hex_color_input_focused:
                    pyperclip.copy(self.hex_color_input_text)
            except:
                pass
            return
        
        # Handle Backspace
        if key == arcade.key.BACKSPACE:
            if self.sprite_name_input_focused and self.cursor_position > 0:
                self.sprite_name_input_text = (
                    self.sprite_name_input_text[:self.cursor_position - 1] +
                    self.sprite_name_input_text[self.cursor_position:]
                )
                self.cursor_position -= 1
                self.cursor_visible = True
                self.cursor_blink_timer = 0.0
            elif self.hex_color_input_focused and self.cursor_position > 0:
                self.hex_color_input_text = (
                    self.hex_color_input_text[:self.cursor_position - 1] +
                    self.hex_color_input_text[self.cursor_position:]
                )
                self.cursor_position -= 1
                self.cursor_visible = True
                self.cursor_blink_timer = 0.0
            return
        
        # Handle Delete
        if key == arcade.key.DELETE:
            if self.sprite_name_input_focused and self.cursor_position < len(self.sprite_name_input_text):
                self.sprite_name_input_text = (
                    self.sprite_name_input_text[:self.cursor_position] +
                    self.sprite_name_input_text[self.cursor_position + 1:]
                )
                self.cursor_visible = True
                self.cursor_blink_timer = 0.0
            elif self.hex_color_input_focused and self.cursor_position < len(self.hex_color_input_text):
                self.hex_color_input_text = (
                    self.hex_color_input_text[:self.cursor_position] +
                    self.hex_color_input_text[self.cursor_position + 1:]
                )
                self.cursor_visible = True
                self.cursor_blink_timer = 0.0
            return
        
        # Handle arrow keys and other navigation
        if key in [arcade.key.LEFT, arcade.key.RIGHT, arcade.key.HOME, arcade.key.END]:
            motion_map = {
                arcade.key.LEFT: arcade.key.MOTION_LEFT,
                arcade.key.RIGHT: arcade.key.MOTION_RIGHT,
                arcade.key.HOME: arcade.key.MOTION_BEGINNING_OF_LINE,
                arcade.key.END: arcade.key.MOTION_END_OF_LINE,
            }
            self.on_text_motion(motion_map[key])
            return
        
        # Let UI manager handle other keys (for buttons, etc.)
        self.ui_manager.on_key_press(key, modifiers)
    
    def _handle_paste(self):
        """Handle paste operation for custom text inputs."""
        try:
            import pyperclip
            clipboard_text = pyperclip.paste()
            if not clipboard_text:
                return False
            
            if self.sprite_name_input_focused:
                # Insert at cursor position
                self.sprite_name_input_text = (
                    self.sprite_name_input_text[:self.cursor_position] +
                    clipboard_text +
                    self.sprite_name_input_text[self.cursor_position:]
                )
                self.cursor_position += len(clipboard_text)
                self.cursor_visible = True
                self.cursor_blink_timer = 0.0
                return True
            
            elif self.hex_color_input_focused:
                # Filter to hex digits and #
                filtered_chars = [c for c in clipboard_text if c in '0123456789abcdefABCDEF#']
                filtered = ''.join(filtered_chars)
                
                if filtered:
                    # Insert at cursor position
                    self.hex_color_input_text = (
                        self.hex_color_input_text[:self.cursor_position] +
                        filtered +
                        self.hex_color_input_text[self.cursor_position:]
                    )
                    # Limit length
                    if self.hex_color_input_text.startswith('#'):
                        self.hex_color_input_text = '#' + self.hex_color_input_text[1:7]
                    else:
                        self.hex_color_input_text = self.hex_color_input_text[:6]
                    
                    # Update cursor position
                    self.cursor_position = min(self.cursor_position + len(filtered), len(self.hex_color_input_text))
                    self.cursor_visible = True
                    self.cursor_blink_timer = 0.0
                    return True
            
            return False
        except Exception as e:
            print(f"Error pasting: {e}")
            return False
    
    def _apply_hex_color(self):
        """Apply hex color from input to palette."""
        hex_text = self.hex_color_input_text
        hex_digits = hex_text.replace("#", "")
        
        if len(hex_digits) == 6:
            try:
                hex_color = int(hex_digits, 16)
                r = (hex_color >> 16) & 0xFF
                g = (hex_color >> 8) & 0xFF
                b = hex_color & 0xFF
                new_color = (r, g, b)
                # Add to palette if not already there
                if new_color not in self.colors:
                    self.colors.append(new_color)
                self.selected_color = new_color
                # Clear hex input after applying
                self.hex_color_input_text = ""
                self.cursor_position = 0
            except ValueError:
                pass
    
    def _handle_copy(self):
        """Manually handle copy operation."""
        try:
            # Update focus before copying
            self._update_focused_input()
            
            # Also check UI manager directly
            focused_widget = None
            try:
                if hasattr(self.ui_manager, 'focused_widget'):
                    focused_widget = self.ui_manager.focused_widget
                elif hasattr(self.ui_manager, '_focused_widget'):
                    focused_widget = getattr(self.ui_manager, '_focused_widget', None)
            except:
                pass
            
            # Check hex color input FIRST
            if ((self.focused_input == self.hex_color_input_widget or 
                 focused_widget == self.hex_color_input_widget) and 
                self.hex_color_input_widget):
                pyperclip.copy(self.hex_color_input_widget.text)
            elif ((self.focused_input == self.sprite_name_input or 
                   focused_widget == self.sprite_name_input) and 
                  self.sprite_name_input):
                pyperclip.copy(self.sprite_name_input.text)
        except Exception as e:
            print(f"Error copying: {e}")
    
    def on_key_release(self, key, modifiers):
        """Handle key release for paste functionality."""
        self.ui_manager.on_key_release(key, modifiers)
    
    def on_text(self, text):
        """Handle text input - custom implementation."""
        if self.sprite_name_input_focused:
            # Insert text at cursor position
            self.sprite_name_input_text = (
                self.sprite_name_input_text[:self.cursor_position] + 
                text + 
                self.sprite_name_input_text[self.cursor_position:]
            )
            self.cursor_position += len(text)
            self.cursor_visible = True  # Reset cursor blink
            self.cursor_blink_timer = 0.0
        elif self.hex_color_input_focused:
            # For hex color, filter to only allow hex digits and #
            filtered = ''.join(c for c in text if c in '0123456789abcdefABCDEF#')
            if filtered:
                # Insert at cursor position
                self.hex_color_input_text = (
                    self.hex_color_input_text[:self.cursor_position] + 
                    filtered + 
                    self.hex_color_input_text[self.cursor_position:]
                )
                self.cursor_position += len(filtered)
                # Limit length
                if self.hex_color_input_text.startswith('#'):
                    self.hex_color_input_text = '#' + self.hex_color_input_text[1:7]
                else:
                    self.hex_color_input_text = self.hex_color_input_text[:6]
                    # Update cursor position if text was truncated
                    if self.cursor_position > len(self.hex_color_input_text):
                        self.cursor_position = len(self.hex_color_input_text)
                self.cursor_visible = True
                self.cursor_blink_timer = 0.0
    
    def on_text_motion(self, motion):
        """Handle text motion (cursor movement)."""
        if self.sprite_name_input_focused:
            text = self.sprite_name_input_text
            if motion == arcade.key.MOTION_LEFT:
                self.cursor_position = max(0, self.cursor_position - 1)
            elif motion == arcade.key.MOTION_RIGHT:
                self.cursor_position = min(len(text), self.cursor_position + 1)
            elif motion == arcade.key.MOTION_BEGINNING_OF_LINE:
                self.cursor_position = 0
            elif motion == arcade.key.MOTION_END_OF_LINE:
                self.cursor_position = len(text)
            self.cursor_visible = True
            self.cursor_blink_timer = 0.0
        elif self.hex_color_input_focused:
            text = self.hex_color_input_text
            if motion == arcade.key.MOTION_LEFT:
                self.cursor_position = max(0, self.cursor_position - 1)
            elif motion == arcade.key.MOTION_RIGHT:
                self.cursor_position = min(len(text), self.cursor_position + 1)
            elif motion == arcade.key.MOTION_BEGINNING_OF_LINE:
                self.cursor_position = 0
            elif motion == arcade.key.MOTION_END_OF_LINE:
                self.cursor_position = len(text)
            self.cursor_visible = True
            self.cursor_blink_timer = 0.0
    
    def on_text_motion_select(self, motion):
        """Handle text motion with selection (not implemented yet)."""
        # Selection not implemented for now
        pass
    
    def _on_clear_click(self, event: UIOnClickEvent):
        """Handle clear button click."""
        self.canvas = [[(0, 0, 0) for _ in range(self.grid_size)] for _ in range(self.grid_size)]
    
    def _on_save_click(self, event: UIOnClickEvent):
        """Handle save button click."""
        self._save_sprite()
    
    def _on_exit_click(self, event: UIOnClickEvent):
        """Handle exit button click."""
        import sys
        sys.exit(0)
    
    def _save_sprite(self):
        """Save the current canvas as a sprite image."""
        if not self.sprite_name:
            print("Error: Please enter a sprite name")
            return
        
        # Create PIL image
        img = Image.new('RGB', (self.grid_size, self.grid_size), (0, 0, 0))
        pixels = img.load()
        
        # Copy canvas to image (save directly without flipping)
        # Canvas row 0 = top row, should map to image y = 0 (top)
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                color = self.canvas[row][col]
                pixels[col, row] = color
        
        # Save to sprites directory
        filepath = os.path.join(SPRITES_DIR, f"{self.sprite_name}.png")
        img.save(filepath)
        print(f"Sprite saved: {filepath}")
        
        # Show confirmation message
        self.saved_text = arcade.Text(
            f"Saved: {self.sprite_name}.png",
            self.canvas_x, self.canvas_height + 60,
            arcade.color.GREEN, 16, bold=True
        )
        
        # Clear saved text after a delay (you'd need to use a timer for this, but for now just show it)


def main():
    """Run the pixel editor."""
    window = PixelEditorWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
