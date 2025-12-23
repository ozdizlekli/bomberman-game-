"""
Abstract Factory Pattern - Theme Factory
Creates different wall types based on theme
"""
from abc import ABC, abstractmethod
from src.models.entities.wall import (
    DesertUnbreakableWall, DesertBreakableWall, DesertHardWall,
    ForestUnbreakableWall, ForestBreakableWall, ForestHardWall,
    CityUnbreakableWall, CityBreakableWall, CityHardWall
)


class ThemeFactory(ABC):
    """Abstract Factory for creating themed walls"""
    
    @abstractmethod
    def create_unbreakable_wall(self, x, y):
        """Create unbreakable wall"""
        pass
    
    @abstractmethod
    def create_breakable_wall(self, x, y):
        """Create breakable wall"""
        pass
    
    @abstractmethod
    def create_hard_wall(self, x, y):
        """Create hard wall"""
        pass
    
    @abstractmethod
    def get_theme_name(self):
        """Get theme name"""
        pass
    
    @abstractmethod
    def get_background_color(self):
        """Get background color for this theme"""
        pass


class DesertThemeFactory(ThemeFactory):
    """Desert theme factory"""
    
    def create_unbreakable_wall(self, x, y):
        return DesertUnbreakableWall(x, y)
    
    def create_breakable_wall(self, x, y):
        return DesertBreakableWall(x, y)
    
    def create_hard_wall(self, x, y):
        return DesertHardWall(x, y)
    
    def get_theme_name(self):
        return "Desert"
    
    def get_background_color(self):
        return (238, 220, 130)  # Light sandy color


class ForestThemeFactory(ThemeFactory):
    """Forest theme factory"""
    
    def create_unbreakable_wall(self, x, y):
        return ForestUnbreakableWall(x, y)
    
    def create_breakable_wall(self, x, y):
        return ForestBreakableWall(x, y)
    
    def create_hard_wall(self, x, y):
        return ForestHardWall(x, y)
    
    def get_theme_name(self):
        return "Forest"
    
    def get_background_color(self):
        return (144, 238, 144)  # Light green


class CityThemeFactory(ThemeFactory):
    """City theme factory"""
    
    def create_unbreakable_wall(self, x, y):
        return CityUnbreakableWall(x, y)
    
    def create_breakable_wall(self, x, y):
        return CityBreakableWall(x, y)
    
    def create_hard_wall(self, x, y):
        return CityHardWall(x, y)
    
    def get_theme_name(self):
        return "City"
    
    def get_background_color(self):
        return (192, 192, 192)  # Light gray


class ThemeManager:
    """Manages theme switching"""
    
    def __init__(self):
        self.themes = {
            'desert': DesertThemeFactory(),
            'forest': ForestThemeFactory(),
            'city': CityThemeFactory()
        }
        self.current_theme_name = 'desert'
    
    def get_current_theme(self):
        """Get current theme factory"""
        return self.themes[self.current_theme_name]
    
    def switch_theme(self):
        """Switch to next theme"""
        theme_order = ['desert', 'forest', 'city']
        current_index = theme_order.index(self.current_theme_name)
        next_index = (current_index + 1) % len(theme_order)
        self.current_theme_name = theme_order[next_index]
        return self.get_current_theme()
    
    def get_theme_by_name(self, name):
        """Get specific theme by name"""
        return self.themes.get(name.lower())
