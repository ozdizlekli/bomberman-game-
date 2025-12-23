"""
Enemy entity - Uses Strategy Pattern for AI
"""
import random
from collections import deque

class Enemy:
    """Enemy entity with configurable AI strategy"""
    
    def __init__(self, x, y, movement_strategy):
        self.x = x
        self.y = y
        self.movement_strategy = movement_strategy
        self.alive = True
        self.speed = 1
        self.color = (255, 0, 0)  # Red
        
    def update(self, game_map, players, cell_size):
        """Update enemy using its movement strategy"""
        if self.alive and self.movement_strategy:
            dx, dy = self.movement_strategy.calculate_move(
                self.x, self.y, game_map, players, cell_size
            )
            self.move(dx, dy)
    
    def move(self, dx, dy):
        """Move enemy"""
        if self.alive:
            self.x += dx * self.speed
            self.y += dy * self.speed
    
    def die(self):
        """Enemy dies"""
        self.alive = False
    
    def is_alive(self):
        """Check if enemy is alive"""
        return self.alive
    
    def get_grid_position(self, cell_size):
        """Get grid position"""
        grid_x = int(self.x / cell_size)
        grid_y = int(self.y / cell_size)
        return grid_x, grid_y
    
    def set_strategy(self, strategy):
        """Change movement strategy at runtime"""
        self.movement_strategy = strategy
    
    def to_dict(self):
        """Serialize to dictionary"""
        return {
            'x': self.x,
            'y': self.y,
            'alive': self.alive,
            'speed': self.speed,
            'strategy': self.movement_strategy.__class__.__name__ if self.movement_strategy else None
        }
