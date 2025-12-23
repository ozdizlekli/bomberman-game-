"""
Player entity - Base class for player decorator pattern
"""

class Player:
    """Base Player class"""
    
    def __init__(self, player_id, x, y, color):
        self.id = player_id
        self.x = x
        self.y = y
        self.color = color
        self.alive = True
        self.speed = 2
        self.max_bombs = 1
        self.bomb_power = 1
        self.wins = 0
        self.losses = 0
        self.direction = "down"
        
    def move(self, dx, dy):
        """Move player"""
        if self.alive:
            self.x += dx * self.get_speed()
            self.y += dy * self.get_speed()
            
            # Update direction
            if dx > 0:
                self.direction = "right"
            elif dx < 0:
                self.direction = "left"
            elif dy > 0:
                self.direction = "down"
            elif dy < 0:
                self.direction = "up"
    
    def get_speed(self):
        """Get current speed"""
        return self.speed
    
    def get_max_bombs(self):
        """Get maximum bombs"""
        return self.max_bombs
    
    def get_bomb_power(self):
        """Get bomb explosion power"""
        return self.bomb_power
    
    def die(self):
        """Player dies"""
        self.alive = False
    
    def is_alive(self):
        """Check if player is alive"""
        return self.alive
    
    def get_grid_position(self, cell_size):
        """Get grid position"""
        grid_x = int(self.x / cell_size)
        grid_y = int(self.y / cell_size)
        return grid_x, grid_y
    
    def to_dict(self):
        """Serialize to dictionary"""
        return {
            'id': self.id,
            'x': self.x,
            'y': self.y,
            'color': self.color,
            'alive': self.alive,
            'speed': self.speed,
            'max_bombs': self.max_bombs,
            'bomb_power': self.bomb_power,
            'direction': self.direction,
            'wins': self.wins,
            'losses': self.losses
        }
    
    def from_dict(self, data):
        """Deserialize from dictionary"""
        self.x = data['x']
        self.y = data['y']
        self.alive = data['alive']
        self.speed = data['speed']
        self.max_bombs = data['max_bombs']
        self.bomb_power = data['bomb_power']
        self.direction = data.get('direction', 'down')
