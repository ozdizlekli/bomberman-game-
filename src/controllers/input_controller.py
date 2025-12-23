"""
Input Controller - Handles keyboard/mouse input
"""
import pygame


class InputController:
    """Handles user input"""
    
    def __init__(self):
        self.keys_pressed = {}
        self.mouse_pos = (0, 0)
        self.mouse_buttons = {}
    
    def update(self):
        """Update input state"""
        self.keys_pressed = pygame.key.get_pressed()
        self.mouse_pos = pygame.mouse.get_pos()
        self.mouse_buttons = pygame.mouse.get_pressed()
    
    def is_key_pressed(self, key):
        """Check if key is currently pressed"""
        return self.keys_pressed.get(key, False)
    
    def get_keys(self):
        """Get all pressed keys"""
        return self.keys_pressed
    
    def get_mouse_position(self):
        """Get mouse position"""
        return self.mouse_pos
    
    def is_mouse_button_pressed(self, button=0):
        """Check if mouse button is pressed"""
        if button < len(self.mouse_buttons):
            return self.mouse_buttons[button]
        return False
