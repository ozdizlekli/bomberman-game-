"""
Decorator Pattern - Player Power-up Decorators
Adds abilities to player dynamically
"""
from src.models.entities.player import Player


class PlayerDecorator(Player):
    """Abstract decorator for Player"""
    
    def __init__(self, player):
        self._wrapped_player = player
        # Copy attributes from wrapped player
        self.id = player.id
        self.x = player.x
        self.y = player.y
        self.color = player.color
        self.alive = player.alive
        self.speed = player.speed
        self.max_bombs = player.max_bombs
        self.bomb_power = player.bomb_power
        self.wins = player.wins
        self.losses = player.losses
        self.direction = player.direction
    
    def get_speed(self):
        return self._wrapped_player.get_speed()
    
    def get_max_bombs(self):
        return self._wrapped_player.get_max_bombs()
    
    def get_bomb_power(self):
        return self._wrapped_player.get_bomb_power()


class SpeedBoostDecorator(PlayerDecorator):
    """Increases player speed"""
    
    def __init__(self, player, boost_amount=1):
        super().__init__(player)
        self.boost_amount = boost_amount
    
    def get_speed(self):
        return self._wrapped_player.get_speed() + self.boost_amount


class BombCountDecorator(PlayerDecorator):
    """Increases maximum bomb count"""
    
    def __init__(self, player, additional_bombs=1):
        super().__init__(player)
        self.additional_bombs = additional_bombs
    
    def get_max_bombs(self):
        return self._wrapped_player.get_max_bombs() + self.additional_bombs


class BombPowerDecorator(PlayerDecorator):
    """Increases bomb explosion power"""
    
    def __init__(self, player, additional_power=1):
        super().__init__(player)
        self.additional_power = additional_power
    
    def get_bomb_power(self):
        return self._wrapped_player.get_bomb_power() + self.additional_power


class PowerUpApplier:
    """Helper class to apply power-ups to players"""
    
    @staticmethod
    def apply_powerup(player, powerup_type):
        """Apply power-up decorator to player"""
        if powerup_type == 'speed':
            # Update base player speed
            player.speed += 1
            print(f"Player {player.id} speed boost! New speed: {player.speed}")
        
        elif powerup_type == 'bomb_count':
            # Update base player max bombs
            player.max_bombs += 1
            print(f"Player {player.id} bomb count increased! New max: {player.max_bombs}")
        
        elif powerup_type == 'bomb_power':
            # Update base player bomb power
            player.bomb_power += 1
            print(f"Player {player.id} bomb power increased! New power: {player.bomb_power}")
        
        return player
