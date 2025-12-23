"""
Game State - Model in MVC pattern
Also acts as Subject in Observer pattern
"""
import random
from src.patterns.observers.game_observer import Subject
from src.models.entities.bomb import Bomb
from src.models.entities.powerup import PowerUp
from src.models.entities.enemy import Enemy
from src.patterns.strategies.movement_strategy import (
    StaticMovementStrategy, ChasingStrategy, IntelligentStrategy
)


class GameState(Subject):
    """Central game state - Model in MVC"""
    
    def __init__(self, width, height, cell_size, theme_factory):
        super().__init__()
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.theme_factory = theme_factory
        
        self.grid_width = width // cell_size
        self.grid_height = height // cell_size
        
        # Game entities
        self.players = []
        self.bombs = []
        self.powerups = []
        self.enemies = []
        self.explosions = []
        
        # Game map (0 = empty, 1 = wall)
        self.game_map = [[0 for _ in range(self.grid_width)] for _ in range(self.grid_height)]
        self.walls = []
        
        # Game state
        self.game_over = False
        self.winner_id = None
        
        # Initialize map
        self.generate_map()
        self.spawn_enemies()
    
    def generate_map(self):
        """Generate game map with walls using current theme"""
        self.walls.clear()
        
        # Border walls (unbreakable)
        for x in range(self.grid_width):
            for y in range(self.grid_height):
                # Borders
                if x == 0 or x == self.grid_width - 1 or y == 0 or y == self.grid_height - 1:
                    wall = self.theme_factory.create_unbreakable_wall(
                        x * self.cell_size, y * self.cell_size
                    )
                    self.walls.append(wall)
                    self.game_map[y][x] = 1
                
                # Grid pattern of unbreakable walls
                elif x % 2 == 0 and y % 2 == 0:
                    wall = self.theme_factory.create_unbreakable_wall(
                        x * self.cell_size, y * self.cell_size
                    )
                    self.walls.append(wall)
                    self.game_map[y][x] = 1
        
        # Add random breakable and hard walls
        for x in range(1, self.grid_width - 1):
            for y in range(1, self.grid_height - 1):
                # Skip if already has wall
                if self.game_map[y][x] == 1:
                    continue
                
                # Skip spawn areas for players (corners)
                if (x <= 2 and y <= 2) or (x >= self.grid_width - 3 and y >= self.grid_height - 3):
                    continue
                
                # 40% chance of wall
                if random.random() < 0.4:
                    wall_type = random.random()
                    
                    if wall_type < 0.6:  # 60% breakable
                        wall = self.theme_factory.create_breakable_wall(
                            x * self.cell_size, y * self.cell_size
                        )
                    else:  # 40% hard wall
                        wall = self.theme_factory.create_hard_wall(
                            x * self.cell_size, y * self.cell_size
                        )
                    
                    self.walls.append(wall)
                    self.game_map[y][x] = 1
    
    def spawn_enemies(self):
        """Spawn enemies with different AI strategies"""
        self.enemies.clear()
        
        # Spawn 3 enemies with different strategies
        strategies = [
            StaticMovementStrategy(),
            ChasingStrategy(),
            IntelligentStrategy()
        ]
        
        spawn_positions = [
            (self.cell_size * 3, self.cell_size * (self.grid_height // 2)),
            (self.cell_size * (self.grid_width - 4), self.cell_size * (self.grid_height // 2)),
            (self.cell_size * (self.grid_width // 2), self.cell_size * 3)
        ]
        
        for i, (x, y) in enumerate(spawn_positions[:len(strategies)]):
            enemy = Enemy(x, y, strategies[i])
            self.enemies.append(enemy)
    
    def add_player(self, player):
        """Add player to game"""
        self.players.append(player)
    
    def place_bomb(self, player):
        """Place bomb at player position"""
        # Count current bombs by this player
        player_bombs = sum(1 for bomb in self.bombs if bomb.owner_id == player.id and not bomb.exploded)
        
        if player_bombs >= player.get_max_bombs():
            return False
        
        # Get grid position
        grid_x, grid_y = player.get_grid_position(self.cell_size)
        
        # Check if bomb already exists at this position
        for bomb in self.bombs:
            bomb_grid_x, bomb_grid_y = bomb.get_grid_position(self.cell_size)
            if bomb_grid_x == grid_x and bomb_grid_y == grid_y and not bomb.exploded:
                return False
        
        # Create bomb at grid center
        bomb_x = grid_x * self.cell_size + self.cell_size // 2
        bomb_y = grid_y * self.cell_size + self.cell_size // 2
        
        bomb = Bomb(bomb_x, bomb_y, player.get_bomb_power(), player.id)
        self.bombs.append(bomb)
        
        return True
    
    def update(self):
        """Update game state"""
        if self.game_over:
            return
        
        # Update enemies
        for enemy in self.enemies:
            if enemy.is_alive():
                enemy.update(self.game_map, self.players, self.cell_size)
        
        # Check bomb explosions
        for bomb in self.bombs:
            if not bomb.exploded and bomb.should_explode():
                self.explode_bomb(bomb)
                self.notify('bomb_exploded', {'x': bomb.x, 'y': bomb.y, 'power': bomb.power})
        
        # Update explosions (remove after delay)
        self.explosions = [exp for exp in self.explosions if exp['time'] > 0]
        for exp in self.explosions:
            exp['time'] -= 1
        
        # Check collisions
        self.check_collisions()
        
        # Check game over
        self.check_game_over()
    
    def explode_bomb(self, bomb):
        """Handle bomb explosion"""
        bomb.explode()
        
        grid_x, grid_y = bomb.get_grid_position(self.cell_size)
        
        # Create explosion in 4 directions
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        explosion_cells = [(grid_x, grid_y)]
        
        for dx, dy in directions:
            for distance in range(1, bomb.power + 1):
                ex = grid_x + dx * distance
                ey = grid_y + dy * distance
                
                # Out of bounds
                if ex < 0 or ex >= self.grid_width or ey < 0 or ey >= self.grid_height:
                    break
                
                # Check for walls
                wall_destroyed = False
                for wall in self.walls:
                    wall_grid_x = int(wall.x / self.cell_size)
                    wall_grid_y = int(wall.y / self.cell_size)
                    
                    if wall_grid_x == ex and wall_grid_y == ey and not wall.is_destroyed():
                        if wall.can_be_destroyed():
                            was_destroyed = wall.hit()
                            
                            if was_destroyed:
                                # Spawn power-up (30% chance)
                                if random.random() < 0.3:
                                    powerup_type = random.choice(['speed', 'bomb_count', 'bomb_power'])
                                    powerup = PowerUp(
                                        ex * self.cell_size + self.cell_size // 2,
                                        ey * self.cell_size + self.cell_size // 2,
                                        powerup_type
                                    )
                                    self.powerups.append(powerup)
                                
                                self.game_map[ey][ex] = 0
                            
                            wall_destroyed = True
                        else:
                            wall_destroyed = True
                        break
                
                if wall_destroyed:
                    explosion_cells.append((ex, ey))
                    break
                
                explosion_cells.append((ex, ey))
        
        # Add explosions for visual effect
        for ex, ey in explosion_cells:
            self.explosions.append({
                'x': ex * self.cell_size,
                'y': ey * self.cell_size,
                'time': 20  # frames
            })
    
    def check_collisions(self):
        """Check collisions between entities"""
        # Check player-enemy collisions
        for player in self.players:
            if not player.is_alive():
                continue
            
            for enemy in self.enemies:
                if not enemy.is_alive():
                    continue
                
                # Simple collision detection
                distance = abs(player.x - enemy.x) + abs(player.y - enemy.y)
                if distance < self.cell_size:
                    player.die()
                    self.notify('player_died', {'player_id': player.id, 'cause': 'enemy'})
        
        # Check player-explosion collisions
        for player in self.players:
            if not player.is_alive():
                continue
            
            player_grid_x, player_grid_y = player.get_grid_position(self.cell_size)
            
            for exp in self.explosions:
                exp_grid_x = int(exp['x'] / self.cell_size)
                exp_grid_y = int(exp['y'] / self.cell_size)
                
                if player_grid_x == exp_grid_x and player_grid_y == exp_grid_y:
                    player.die()
                    self.notify('player_died', {'player_id': player.id, 'cause': 'explosion'})
        
        # Check enemy-explosion collisions
        for enemy in self.enemies:
            if not enemy.is_alive():
                continue
            
            enemy_grid_x, enemy_grid_y = enemy.get_grid_position(self.cell_size)
            
            for exp in self.explosions:
                exp_grid_x = int(exp['x'] / self.cell_size)
                exp_grid_y = int(exp['y'] / self.cell_size)
                
                if enemy_grid_x == exp_grid_x and enemy_grid_y == exp_grid_y:
                    enemy.die()
        
        # Check player-powerup collisions
        for player in self.players:
            if not player.is_alive():
                continue
            
            player_grid_x, player_grid_y = player.get_grid_position(self.cell_size)
            
            for powerup in self.powerups:
                if powerup.is_collected():
                    continue
                
                powerup_grid_x, powerup_grid_y = powerup.get_grid_position(self.cell_size)
                
                if player_grid_x == powerup_grid_x and player_grid_y == powerup_grid_y:
                    powerup.collect()
                    self.apply_powerup(player, powerup.type)
                    self.notify('powerup_collected', {'player_id': player.id, 'type': powerup.type})
    
    def apply_powerup(self, player, powerup_type):
        """Apply power-up to player"""
        from src.patterns.decorators.player_decorator import PowerUpApplier
        PowerUpApplier.apply_powerup(player, powerup_type)
    
    def check_game_over(self):
        """Check if game is over"""
        alive_players = [p for p in self.players if p.is_alive()]
        
        if len(alive_players) <= 1:
            self.game_over = True
            
            if alive_players:
                self.winner_id = alive_players[0].id
                alive_players[0].wins += 1
                
                # Update losses for dead players
                for player in self.players:
                    if not player.is_alive():
                        player.losses += 1
                
                self.notify('game_over', {
                    'winner_id': self.winner_id,
                    'loser_id': [p.id for p in self.players if not p.is_alive()]
                })
            else:
                self.notify('game_over', {'winner_id': None, 'loser_id': []})
    
    def is_position_walkable(self, x, y):
        """Check if position is walkable"""
        grid_x = int(x / self.cell_size)
        grid_y = int(y / self.cell_size)
        
        # Out of bounds
        if grid_x < 0 or grid_x >= self.grid_width or grid_y < 0 or grid_y >= self.grid_height:
            return False
        
        # Check walls
        return self.game_map[grid_y][grid_x] == 0
    
    def change_theme(self, theme_factory):
        """Change game theme and regenerate map"""
        self.theme_factory = theme_factory
        
        # Save player positions
        player_positions = [(p.x, p.y, p.id) for p in self.players]
        
        # Regenerate map
        self.generate_map()
        
        # Restore players
        self.players.clear()
        return player_positions
    
    def to_dict(self):
        """Serialize game state to dictionary"""
        return {
            'players': [p.to_dict() for p in self.players],
            'bombs': [b.to_dict() for b in self.bombs],
            'powerups': [p.to_dict() for p in self.powerups],
            'enemies': [e.to_dict() for e in self.enemies],
            'explosions': self.explosions,
            'game_over': self.game_over,
            'winner_id': self.winner_id
        }
