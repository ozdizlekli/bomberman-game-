"""
Bomb entity
"""
import time

class Bomb:
    """Bomb placed by player"""
    
    def __init__(self, x, y, power, owner_id, explosion_time=3.0):
        self.x = x
        self.y = y
        self.power = power
        self.owner_id = owner_id
        self.placed_time = time.time()
        self.explosion_time = explosion_time
        self.exploded = False
        
    def should_explode(self):
        """Check if bomb should explode"""
        return time.time() - self.placed_time >= self.explosion_time
    
    def explode(self):
        """Explode the bomb"""
        self.exploded = True
        
    def get_grid_position(self, cell_size):
        """Get grid position"""
        grid_x = int(self.x / cell_size)
        grid_y = int(self.y / cell_size)
        return grid_x, grid_y
    
    def get_time_remaining(self):
        """Get remaining time before explosion"""
        elapsed = time.time() - self.placed_time
        remaining = self.explosion_time - elapsed
        return max(0, remaining)
    
    def to_dict(self):
        """Serialize to dictionary"""
        return {
            'x': self.x,
            'y': self.y,
            'power': self.power,
            'owner_id': self.owner_id,
            'placed_time': self.placed_time,
            'explosion_time': self.explosion_time,
            'exploded': self.exploded
        }
    
    @staticmethod
    def from_dict(data):
        """Deserialize from dictionary"""
        bomb = Bomb(
            data['x'],
            data['y'],
            data['power'],
            data['owner_id'],
            data['explosion_time']
        )
        bomb.placed_time = data['placed_time']
        bomb.exploded = data['exploded']
        return bomb
