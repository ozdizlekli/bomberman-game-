"""
Wall entities - Abstract Factory Pattern implementation
"""
from abc import ABC, abstractmethod

class Wall(ABC):
    """Abstract Wall class"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.destroyed = False
        
    @abstractmethod
    def get_color(self):
        """Get wall color"""
        pass
    
    @abstractmethod
    def can_be_destroyed(self):
        """Check if wall can be destroyed"""
        pass
    
    @abstractmethod
    def hit(self):
        """Wall is hit by explosion"""
        pass
    
    def is_destroyed(self):
        """Check if wall is destroyed"""
        return self.destroyed


# ==================== UNBREAKABLE WALLS ====================

class UnbreakableWall(Wall):
    """Unbreakable wall - cannot be destroyed"""
    
    def can_be_destroyed(self):
        return False
    
    def hit(self):
        # Cannot be destroyed
        return False


class DesertUnbreakableWall(UnbreakableWall):
    """Desert theme unbreakable wall"""
    
    def get_color(self):
        return (139, 90, 43)  # Brown (sand/stone)


class ForestUnbreakableWall(UnbreakableWall):
    """Forest theme unbreakable wall"""
    
    def get_color(self):
        return (34, 139, 34)  # Forest green


class CityUnbreakableWall(UnbreakableWall):
    """City theme unbreakable wall"""
    
    def get_color(self):
        return (105, 105, 105)  # Dark gray (concrete)


# ==================== BREAKABLE WALLS ====================

class BreakableWall(Wall):
    """Breakable wall - destroyed with single hit"""
    
    def can_be_destroyed(self):
        return True
    
    def hit(self):
        self.destroyed = True
        return True  # Returns True if wall was destroyed


class DesertBreakableWall(BreakableWall):
    """Desert theme breakable wall"""
    
    def get_color(self):
        return (210, 180, 140)  # Tan (sand)


class ForestBreakableWall(BreakableWall):
    """Forest theme breakable wall"""
    
    def get_color(self):
        return (107, 142, 35)  # Olive green


class CityBreakableWall(BreakableWall):
    """City theme breakable wall"""
    
    def get_color(self):
        return (160, 82, 45)  # Sienna (brick)


# ==================== HARD WALLS ====================

class HardWall(Wall):
    """Hard wall - requires multiple hits to destroy"""
    
    def __init__(self, x, y, hit_points=2):
        super().__init__(x, y)
        self.max_hit_points = hit_points
        self.current_hit_points = hit_points
    
    def can_be_destroyed(self):
        return True
    
    def hit(self):
        """Hit the wall - reduces hit points"""
        self.current_hit_points -= 1
        if self.current_hit_points <= 0:
            self.destroyed = True
            return True  # Wall destroyed
        return False  # Wall damaged but not destroyed
    
    def get_damage_percentage(self):
        """Get damage percentage (0.0 to 1.0)"""
        return 1.0 - (self.current_hit_points / self.max_hit_points)


class DesertHardWall(HardWall):
    """Desert theme hard wall"""
    
    def get_color(self):
        # Color changes based on damage
        damage = self.get_damage_percentage()
        base_color = 184
        damaged_color = int(base_color - (damage * 50))
        return (damaged_color, 134, 11)  # Dark golden rod (gets darker when damaged)


class ForestHardWall(HardWall):
    """Forest theme hard wall"""
    
    def get_color(self):
        # Color changes based on damage
        damage = self.get_damage_percentage()
        base_color = 85
        damaged_color = int(base_color - (damage * 30))
        return (damaged_color, 107, 47)  # Dark olive green (gets darker when damaged)


class CityHardWall(HardWall):
    """City theme hard wall"""
    
    def get_color(self):
        # Color changes based on damage
        damage = self.get_damage_percentage()
        base_color = 128
        damaged_color = int(base_color - (damage * 40))
        return (damaged_color, damaged_color, damaged_color)  # Gray (gets darker when damaged)
