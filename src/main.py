"""
Main Entry Point - Bomberman Game
MVC Architecture with Design Patterns
"""
import pygame
import sys
import asyncio
from threading import Thread

from src.controllers.game_controller import GameController
from src.controllers.input_controller import InputController
from src.controllers.network_controller import NetworkController
from src.views.game_renderer import GameRenderer
from src.patterns.factories.theme_factory import ThemeManager
from src.repositories.database import Database
from src.repositories.user_repository import UserRepository
from src.repositories.leaderboard_repository import LeaderboardRepository


class BombermanGame:
    """Main game class"""
    
    def __init__(self):
        # Constants
        self.WIDTH = 800
        self.HEIGHT = 600
        self.CELL_SIZE = 40
        self.FPS = 60
        
        # Initialize Pygame
        pygame.init()
        self.clock = pygame.time.Clock()
        
        # Initialize database
        self.database = Database()
        self.user_repository = UserRepository(self.database)
        self.leaderboard_repository = LeaderboardRepository(self.database)
        
        # Create or get guest user
        self.current_user = self.user_repository.get_or_create_guest(1)
        
        # Initialize theme manager
        self.theme_manager = ThemeManager()
        
        # Initialize MVC components
        self.game_controller = GameController(
            self.WIDTH, self.HEIGHT, self.CELL_SIZE,
            self.theme_manager, self.user_repository
        )
        self.input_controller = InputController()
        self.renderer = GameRenderer(self.WIDTH, self.HEIGHT)
        
        # Network controller (optional - can play offline)
        self.network_controller = None
        self.network_enabled = False
        
        # Game state
        self.running = True
        self.menu_active = True
        self.menu_selected = 0
        self.menu_options = ["Single Player", "Multiplayer (Host)", "Multiplayer (Join)", "Exit"]
    
    def initialize_game(self, mode='single'):
        """Initialize game based on mode"""
        if mode == 'single':
            # Single player mode
            player = self.game_controller.initialize_local_player(1)
            print(f"Single player initialized: Player {player.id}")
        
        elif mode == 'multiplayer':
            # Try to connect to server
            self.network_enabled = True
            self.network_controller = NetworkController()
            
            # Connect in separate thread to avoid blocking
            async def connect():
                connected = await self.network_controller.connect()
                
                if connected:
                    # Initialize player with assigned ID
                    player = self.game_controller.initialize_local_player(
                        self.network_controller.player_id
                    )
                    
                    # If player 2, also create player 1
                    if self.network_controller.player_id == 2:
                        self.game_controller.add_remote_player(1)
                    
                    # Set game controller reference
                    self.network_controller.set_game_controller(self.game_controller)
                    self.game_controller.set_network_controller(self.network_controller)
                    
                    # Start receiving updates
                    asyncio.create_task(self.network_controller.receive_updates())
                
                else:
                    print("Failed to connect to server. Playing offline...")
                    self.network_enabled = False
                    player = self.game_controller.initialize_local_player(1)
            
            # Run connection
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(connect())
            except:
                print("Network error. Starting single player...")
                self.network_enabled = False
                player = self.game_controller.initialize_local_player(1)
        
        self.menu_active = False
    
    def handle_menu_input(self):
        """Handle menu input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.menu_selected = (self.menu_selected - 1) % len(self.menu_options)
                
                elif event.key == pygame.K_DOWN:
                    self.menu_selected = (self.menu_selected + 1) % len(self.menu_options)
                
                elif event.key == pygame.K_RETURN:
                    if self.menu_selected == 0:  # Single Player
                        self.initialize_game('single')
                    
                    elif self.menu_selected == 1:  # Multiplayer Host
                        print("Starting as host...")
                        self.initialize_game('multiplayer')
                    
                    elif self.menu_selected == 2:  # Multiplayer Join
                        print("Joining as client...")
                        self.initialize_game('multiplayer')
                    
                    elif self.menu_selected == 3:  # Exit
                        self.running = False
    
    def handle_game_input(self):
        """Handle game input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                
                elif event.key == pygame.K_t:
                    # Change theme
                    self.game_controller.change_theme()
                
                elif event.key == pygame.K_r:
                    # Reset game if game over
                    if self.game_controller.get_game_state().game_over:
                        self.game_controller.reset_game()
                        self.initialize_game('single')
        
        # Update input controller
        self.input_controller.update()
        
        # Handle continuous input (movement, bombing)
        keys = self.input_controller.get_keys()
        self.game_controller.handle_input(keys)
    
    def update(self):
        """Update game state"""
        if not self.menu_active:
            self.game_controller.update()
    
    def render(self):
        """Render game"""
        if self.menu_active:
            self.renderer.render_menu("BOMBERMAN", self.menu_options, self.menu_selected)
        else:
            game_state = self.game_controller.get_game_state()
            messages = self.game_controller.get_ui_messages()
            self.renderer.render(game_state, self.theme_manager, messages)
    
    def run(self):
        """Main game loop"""
        print("=" * 50)
        print("BOMBERMAN - Design Patterns Project 2025")
        print("=" * 50)
        print(f"User: {self.current_user['username']}")
        print()
        
        while self.running:
            # Handle input
            if self.menu_active:
                self.handle_menu_input()
            else:
                self.handle_game_input()
            
            # Update
            self.update()
            
            # Render
            self.render()
            
            # Frame rate
            self.clock.tick(self.FPS)
        
        # Cleanup
        self.cleanup()
    
    def cleanup(self):
        """Cleanup resources"""
        # Disconnect from server if connected
        if self.network_controller and self.network_controller.connected:
            try:
                loop = asyncio.get_event_loop()
                loop.run_until_complete(self.network_controller.disconnect())
            except:
                pass
        
        # Close database
        self.database.close()
        
        # Quit pygame
        pygame.quit()
        
        print("\nGame closed. Thank you for playing!")


def main():
    """Main entry point"""
    game = BombermanGame()
    game.run()


if __name__ == "__main__":
    main()
