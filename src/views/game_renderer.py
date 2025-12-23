"""
Game Renderer - View in MVC pattern
Handles all rendering
"""
import pygame


class GameRenderer:
    """Renders game state"""
    
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Bomberman - Design Patterns Project")
        
        # Colors
        self.BLACK = (0, 0, 0)
        self.WHITE = (255, 255, 255)
        self.GRAY = (128, 128, 128)
        
        # Font
        pygame.font.init()
        self.font = pygame.font.Font(None, 24)
        self.large_font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 18)
    
    def render(self, game_state, theme_manager, messages=None):
        """Render complete game state"""
        # Background
        bg_color = theme_manager.get_current_theme().get_background_color()
        self.screen.fill(bg_color)
        
        # Render walls
        self.render_walls(game_state.walls, game_state.cell_size)
        
        # Render powerups
        self.render_powerups(game_state.powerups, game_state.cell_size)
        
        # Render bombs
        self.render_bombs(game_state.bombs, game_state.cell_size)
        
        # Render explosions
        self.render_explosions(game_state.explosions, game_state.cell_size)
        
        # Render enemies
        self.render_enemies(game_state.enemies, game_state.cell_size)
        
        # Render players
        self.render_players(game_state.players, game_state.cell_size)
        
        # Render UI
        self.render_ui(game_state, theme_manager)
        
        # Render messages
        if messages:
            self.render_messages(messages)
        
        # Render game over
        if game_state.game_over:
            self.render_game_over(game_state)
        
        pygame.display.flip()
    
    def render_walls(self, walls, cell_size):
        """Render walls"""
        for wall in walls:
            if not wall.is_destroyed():
                color = wall.get_color()
                rect = pygame.Rect(wall.x, wall.y, cell_size, cell_size)
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, self.BLACK, rect, 1)  # Border
    
    def render_players(self, players, cell_size):
        """Render players"""
        for player in players:
            if player.is_alive():
                # Draw player as circle
                center_x = int(player.x + cell_size // 2)
                center_y = int(player.y + cell_size // 2)
                radius = cell_size // 3
                
                pygame.draw.circle(self.screen, player.color, (center_x, center_y), radius)
                pygame.draw.circle(self.screen, self.BLACK, (center_x, center_y), radius, 2)
                
                # Draw direction indicator
                dir_offsets = {
                    'up': (0, -radius),
                    'down': (0, radius),
                    'left': (-radius, 0),
                    'right': (radius, 0)
                }
                
                if player.direction in dir_offsets:
                    dx, dy = dir_offsets[player.direction]
                    end_x = center_x + dx
                    end_y = center_y + dy
                    pygame.draw.line(self.screen, self.WHITE, (center_x, center_y), (end_x, end_y), 3)
                
                # Draw player ID
                text = self.small_font.render(f"P{player.id}", True, self.WHITE)
                text_rect = text.get_rect(center=(center_x, center_y))
                self.screen.blit(text, text_rect)
    
    def render_bombs(self, bombs, cell_size):
        """Render bombs"""
        for bomb in bombs:
            if not bomb.exploded:
                center_x = int(bomb.x)
                center_y = int(bomb.y)
                radius = cell_size // 4
                
                # Pulsing effect based on time remaining
                time_remaining = bomb.get_time_remaining()
                pulse = int(255 * (time_remaining % 0.5) / 0.5)
                color = (pulse, pulse, pulse)
                
                pygame.draw.circle(self.screen, color, (center_x, center_y), radius)
                pygame.draw.circle(self.screen, self.BLACK, (center_x, center_y), radius, 2)
                
                # Draw timer
                timer_text = self.small_font.render(f"{time_remaining:.1f}", True, self.BLACK)
                timer_rect = timer_text.get_rect(center=(center_x, center_y))
                self.screen.blit(timer_text, timer_rect)
    
    def render_explosions(self, explosions, cell_size):
        """Render explosions"""
        for explosion in explosions:
            alpha = int(255 * (explosion['time'] / 20))
            color = (255, min(alpha, 200), 0)  # Orange
            
            rect = pygame.Rect(explosion['x'], explosion['y'], cell_size, cell_size)
            pygame.draw.rect(self.screen, color, rect)
    
    def render_enemies(self, enemies, cell_size):
        """Render enemies"""
        for enemy in enemies:
            if enemy.is_alive():
                center_x = int(enemy.x + cell_size // 2)
                center_y = int(enemy.y + cell_size // 2)
                size = cell_size // 3
                
                # Draw as square
                rect = pygame.Rect(center_x - size//2, center_y - size//2, size, size)
                pygame.draw.rect(self.screen, enemy.color, rect)
                pygame.draw.rect(self.screen, self.BLACK, rect, 2)
    
    def render_powerups(self, powerups, cell_size):
        """Render power-ups"""
        for powerup in powerups:
            if not powerup.is_collected():
                center_x = int(powerup.x)
                center_y = int(powerup.y)
                size = cell_size // 4
                
                color = powerup.get_color()
                rect = pygame.Rect(center_x - size//2, center_y - size//2, size, size)
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, self.BLACK, rect, 2)
                
                # Draw type indicator
                type_text = {'speed': 'S', 'bomb_count': 'B', 'bomb_power': 'P'}
                text = self.small_font.render(type_text.get(powerup.type, '?'), True, self.BLACK)
                text_rect = text.get_rect(center=(center_x, center_y))
                self.screen.blit(text, text_rect)
    
    def render_ui(self, game_state, theme_manager):
        """Render UI elements"""
        # Theme name
        theme_name = theme_manager.get_current_theme().get_theme_name()
        theme_text = self.font.render(f"Theme: {theme_name} (Press T)", True, self.BLACK)
        self.screen.blit(theme_text, (10, 10))
        
        # Player stats
        y_offset = 40
        for player in game_state.players:
            status = "ALIVE" if player.is_alive() else "DEAD"
            color = (0, 255, 0) if player.is_alive() else (255, 0, 0)
            
            stats_text = self.font.render(
                f"P{player.id}: {status} | Speed:{player.get_speed()} Bombs:{player.get_max_bombs()} Power:{player.get_bomb_power()}",
                True, color
            )
            self.screen.blit(stats_text, (10, y_offset))
            y_offset += 30
        
        # Controls
        controls_text = self.small_font.render("Arrow Keys: Move | Space: Bomb | T: Theme | ESC: Exit", True, self.GRAY)
        self.screen.blit(controls_text, (10, self.height - 25))
    
    def render_messages(self, messages):
        """Render game messages"""
        y_offset = self.height - 60
        for message in messages[-3:]:  # Show last 3 messages
            text = self.small_font.render(message, True, (255, 255, 0))
            self.screen.blit(text, (10, y_offset))
            y_offset -= 20
    
    def render_game_over(self, game_state):
        """Render game over screen"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(128)
        overlay.fill(self.BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Game over text
        if game_state.winner_id:
            text = self.large_font.render(f"Player {game_state.winner_id} Wins!", True, (0, 255, 0))
        else:
            text = self.large_font.render("Draw!", True, (255, 255, 0))
        
        text_rect = text.get_rect(center=(self.width // 2, self.height // 2 - 50))
        self.screen.blit(text, text_rect)
        
        # Instructions
        instruction_text = self.font.render("Press R to restart or ESC to exit", True, self.WHITE)
        instruction_rect = instruction_text.get_rect(center=(self.width // 2, self.height // 2 + 50))
        self.screen.blit(instruction_text, instruction_rect)
    
    def render_menu(self, title, options, selected_index):
        """Render menu screen"""
        self.screen.fill(self.GRAY)
        
        # Title
        title_text = self.large_font.render(title, True, self.WHITE)
        title_rect = title_text.get_rect(center=(self.width // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Options
        y_offset = 200
        for i, option in enumerate(options):
            color = (255, 255, 0) if i == selected_index else self.WHITE
            option_text = self.font.render(option, True, color)
            option_rect = option_text.get_rect(center=(self.width // 2, y_offset))
            self.screen.blit(option_text, option_rect)
            y_offset += 50
        
        pygame.display.flip()
