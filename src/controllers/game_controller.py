"""
Game Controller - Controller in MVC pattern
Handles game logic and input
"""
from src.models.game_state import GameState
from src.models.entities.player import Player
from src.patterns.observers.game_observer import DatabaseObserver, UIObserver


class GameController:
    """Main game controller"""
    
    def __init__(self, width, height, cell_size, theme_manager, user_repository):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.theme_manager = theme_manager
        self.user_repository = user_repository
        
        # Create game state with initial theme
        theme_factory = theme_manager.get_current_theme()
        self.game_state = GameState(width, height, cell_size, theme_factory)
        
        # Attach observers
        self.db_observer = DatabaseObserver(user_repository)
        self.ui_observer = UIObserver()
        
        self.game_state.attach(self.db_observer)
        self.game_state.attach(self.ui_observer)
        
        # Network controller (will be set later)
        self.network_controller = None
        
        # Local player
        self.local_player = None
    
    def initialize_local_player(self, player_id):
        """Initialize local player"""
        # Spawn position based on player ID
        if player_id == 1:
            x = self.cell_size * 1 + self.cell_size // 2
            y = self.cell_size * 1 + self.cell_size // 2
            color = (0, 0, 255)  # Blue
        else:
            x = self.width - self.cell_size * 2
            y = self.height - self.cell_size * 2
            color = (255, 0, 0)  # Red
        
        player = Player(player_id, x, y, color)
        self.game_state.add_player(player)
        self.local_player = player
        
        return player
    
    def add_remote_player(self, player_id):
        """Add remote player"""
        # Opposite spawn position
        if player_id == 1:
            x = self.cell_size * 1 + self.cell_size // 2
            y = self.cell_size * 1 + self.cell_size // 2
            color = (0, 0, 255)  # Blue
        else:
            x = self.width - self.cell_size * 2
            y = self.height - self.cell_size * 2
            color = (255, 0, 0)  # Red
        
        player = Player(player_id, x, y, color)
        self.game_state.add_player(player)
        
        return player
    
    def handle_input(self, keys):
        """Handle player input"""
        if not self.local_player or not self.local_player.is_alive():
            return
        
        import pygame
        
        # Movement
        dx, dy = 0, 0
        
        if keys[pygame.K_LEFT]:
            dx = -1
        elif keys[pygame.K_RIGHT]:
            dx = 1
        
        if keys[pygame.K_UP]:
            dy = -1
        elif keys[pygame.K_DOWN]:
            dy = 1
        
        if dx != 0 or dy != 0:
            # Calculate new position
            new_x = self.local_player.x + dx * self.local_player.get_speed()
            new_y = self.local_player.y + dy * self.local_player.get_speed()
            
            # Check if walkable
            if self.game_state.is_position_walkable(new_x, new_y):
                self.local_player.move(dx, dy)
                
                # Send to network
                if self.network_controller:
                    self.network_controller.send_player_move(self.local_player)
        
        # Place bomb
        if keys[pygame.K_SPACE]:
            if self.game_state.place_bomb(self.local_player):
                # Send to network
                if self.network_controller:
                    self.network_controller.send_bomb_placed(self.local_player)
    
    def update(self):
        """Update game state"""
        self.game_state.update()
    
    def change_theme(self):
        """Change game theme"""
        new_theme = self.theme_manager.switch_theme()
        player_positions = self.game_state.change_theme(new_theme)
        
        # Recreate players at saved positions
        for x, y, pid in player_positions:
            if pid == self.local_player.id:
                self.local_player.x = x
                self.local_player.y = y
                self.game_state.add_player(self.local_player)
    
    def get_game_state(self):
        """Get current game state"""
        return self.game_state
    
    def get_ui_messages(self):
        """Get UI messages from observer"""
        return self.ui_observer.get_recent_messages()
    
    def set_network_controller(self, network_controller):
        """Set network controller"""
        self.network_controller = network_controller
        
        # Attach network observer
        from src.patterns.observers.game_observer import NetworkObserver
        network_observer = NetworkObserver(network_controller)
        self.game_state.attach(network_observer)
    
    def reset_game(self):
        """Reset game for new round"""
        theme_factory = self.theme_manager.get_current_theme()
        self.game_state = GameState(self.width, self.height, self.cell_size, theme_factory)
        
        # Re-attach observers
        self.game_state.attach(self.db_observer)
        self.game_state.attach(self.ui_observer)
        
        # Clear UI messages
        self.ui_observer.clear_messages()
