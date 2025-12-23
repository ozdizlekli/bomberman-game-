"""
PowerUp entity
"""

class PowerUp:
    """Power-up that appears when breakable walls are destroyed"""
    
    def __init__(self, x, y, powerup_type):
        self.x = x
        self.y = y
        self.type = powerup_type  # 'speed', 'bomb_count', 'bomb_power'
        self.collected = False
        
    def collect(self):
        """Collect the power-up"""
        self.collected = True
    
    def is_collected(self):
        """Check if power-up is collected"""
        return self.collected
    
    def get_color(self):
        """Get color based on type"""
        colors = {
            'speed': (0, 255, 255),      # Cyan
            'bomb_count': (255, 255, 0),  # Yellow
            'bomb_power': (255, 165, 0)   # Orange
        }
        return colors.get(self.type, (255, 255, 255))
    
    def get_grid_position(self, cell_size):
        """Get grid position"""
        grid_x = int(self.x / cell_size)
        grid_y = int(self.y / cell_size)
        return grid_x, grid_y
    
    def to_dict(self):
        """Serialize to dictionary"""
        return {
            'x': self.x,
            'y': self.y,
            'type': self.type,
            'collected': self.collected
        }
    
    @staticmethod
    def from_dict(data):
        """Deserialize from dictionary"""
        powerup = PowerUp(data['x'], data['y'], data['type'])
        powerup.collected = data['collected']
        return powerup
