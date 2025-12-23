"""
Strategy Pattern - Enemy Movement Strategies
Different AI behaviors for enemies
"""
from abc import ABC, abstractmethod
import random
from collections import deque


class MovementStrategy(ABC):
    """Abstract strategy for enemy movement"""
    
    @abstractmethod
    def calculate_move(self, enemy_x, enemy_y, game_map, players, cell_size):
        """Calculate next move for enemy"""
        pass


class StaticMovementStrategy(MovementStrategy):
    """Enemy moves in a fixed pattern (back and forth)"""
    
    def __init__(self):
        self.direction = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        self.steps = 0
        self.max_steps = random.randint(20, 40)
    
    def calculate_move(self, enemy_x, enemy_y, game_map, players, cell_size):
        """Move in straight line, reverse when hitting obstacle"""
        self.steps += 1
        
        # Change direction periodically
        if self.steps >= self.max_steps:
            self.direction = (-self.direction[0], -self.direction[1])
            self.steps = 0
            self.max_steps = random.randint(20, 40)
        
        # Check if can move in current direction
        next_x = enemy_x + self.direction[0] * 2
        next_y = enemy_y + self.direction[1] * 2
        
        grid_x = int(next_x / cell_size)
        grid_y = int(next_y / cell_size)
        
        # If blocked, reverse direction
        if not self._is_walkable(grid_x, grid_y, game_map):
            self.direction = (-self.direction[0], -self.direction[1])
            self.steps = 0
        
        return self.direction
    
    def _is_walkable(self, grid_x, grid_y, game_map):
        """Check if position is walkable"""
        if grid_x < 0 or grid_y < 0 or grid_x >= len(game_map[0]) or grid_y >= len(game_map):
            return False
        return game_map[grid_y][grid_x] == 0


class ChasingStrategy(MovementStrategy):
    """Enemy chases the nearest player (simple AI)"""
    
    def calculate_move(self, enemy_x, enemy_y, game_map, players, cell_size):
        """Move towards nearest alive player"""
        # Find nearest alive player
        nearest_player = None
        min_distance = float('inf')
        
        for player in players:
            if player.is_alive():
                distance = abs(player.x - enemy_x) + abs(player.y - enemy_y)
                if distance < min_distance:
                    min_distance = distance
                    nearest_player = player
        
        if not nearest_player:
            return (0, 0)
        
        # Simple chase logic - move towards player
        dx = 0
        dy = 0
        
        if abs(nearest_player.x - enemy_x) > abs(nearest_player.y - enemy_y):
            # Move horizontally
            dx = 1 if nearest_player.x > enemy_x else -1
        else:
            # Move vertically
            dy = 1 if nearest_player.y > enemy_y else -1
        
        # Check if can move in that direction
        next_x = enemy_x + dx * 2
        next_y = enemy_y + dy * 2
        grid_x = int(next_x / cell_size)
        grid_y = int(next_y / cell_size)
        
        if not self._is_walkable(grid_x, grid_y, game_map):
            # Try alternative direction
            if dx != 0:
                dy = 1 if random.random() > 0.5 else -1
                dx = 0
            else:
                dx = 1 if random.random() > 0.5 else -1
                dy = 0
        
        return (dx, dy)
    
    def _is_walkable(self, grid_x, grid_y, game_map):
        """Check if position is walkable"""
        if grid_x < 0 or grid_y < 0 or grid_x >= len(game_map[0]) or grid_y >= len(game_map):
            return False
        return game_map[grid_y][grid_x] == 0


class IntelligentStrategy(MovementStrategy):
    """Enemy uses pathfinding to chase player (A* algorithm)"""
    
    def __init__(self):
        self.path = []
        self.recalculate_counter = 0
    
    def calculate_move(self, enemy_x, enemy_y, game_map, players, cell_size):
        """Use A* pathfinding to find optimal path to player"""
        self.recalculate_counter += 1
        
        # Recalculate path every 10 frames
        if self.recalculate_counter >= 10 or not self.path:
            self.recalculate_counter = 0
            
            # Find nearest alive player
            nearest_player = None
            min_distance = float('inf')
            
            for player in players:
                if player.is_alive():
                    distance = abs(player.x - enemy_x) + abs(player.y - enemy_y)
                    if distance < min_distance:
                        min_distance = distance
                        nearest_player = player
            
            if nearest_player:
                enemy_grid = (int(enemy_x / cell_size), int(enemy_y / cell_size))
                player_grid = (int(nearest_player.x / cell_size), int(nearest_player.y / cell_size))
                
                # Find path using A*
                self.path = self._find_path(enemy_grid, player_grid, game_map)
        
        # Follow path
        if self.path and len(self.path) > 1:
            next_pos = self.path[1]
            current_pos = (int(enemy_x / cell_size), int(enemy_y / cell_size))
            
            dx = next_pos[0] - current_pos[0]
            dy = next_pos[1] - current_pos[1]
            
            # Normalize to -1, 0, or 1
            dx = max(-1, min(1, dx))
            dy = max(-1, min(1, dy))
            
            return (dx, dy)
        
        return (0, 0)
    
    def _find_path(self, start, goal, game_map):
        """A* pathfinding algorithm"""
        if start == goal:
            return [start]
        
        def heuristic(a, b):
            return abs(a[0] - b[0]) + abs(a[1] - b[1])
        
        def get_neighbors(pos):
            x, y = pos
            neighbors = []
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                if (0 <= ny < len(game_map) and 
                    0 <= nx < len(game_map[0]) and 
                    game_map[ny][nx] == 0):
                    neighbors.append((nx, ny))
            return neighbors
        
        frontier = [(0, start)]
        came_from = {start: None}
        cost_so_far = {start: 0}
        
        while frontier:
            # Get node with lowest cost
            frontier.sort(key=lambda x: x[0])
            current_cost, current = frontier.pop(0)
            
            if current == goal:
                # Reconstruct path
                path = []
                while current:
                    path.append(current)
                    current = came_from[current]
                path.reverse()
                return path
            
            for next_pos in get_neighbors(current):
                new_cost = cost_so_far[current] + 1
                
                if next_pos not in cost_so_far or new_cost < cost_so_far[next_pos]:
                    cost_so_far[next_pos] = new_cost
                    priority = new_cost + heuristic(goal, next_pos)
                    frontier.append((priority, next_pos))
                    came_from[next_pos] = current
        
        return [start]  # No path found
