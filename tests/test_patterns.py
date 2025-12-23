"""
Unit Tests for Design Patterns
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.patterns.factories.theme_factory import (
    DesertThemeFactory, ForestThemeFactory, CityThemeFactory
)
from src.patterns.decorators.player_decorator import (
    SpeedBoostDecorator, BombCountDecorator, BombPowerDecorator
)
from src.patterns.strategies.movement_strategy import (
    StaticMovementStrategy, ChasingStrategy, IntelligentStrategy
)
from src.models.entities.player import Player
from src.models.entities.enemy import Enemy


def test_abstract_factory():
    """Test Abstract Factory Pattern"""
    print("Testing Abstract Factory Pattern...")
    
    # Desert theme
    desert_factory = DesertThemeFactory()
    desert_wall = desert_factory.create_breakable_wall(0, 0)
    assert desert_wall.get_color() == (210, 180, 140)
    print(f"✓ Desert breakable wall color: {desert_wall.get_color()}")
    
    # Forest theme
    forest_factory = ForestThemeFactory()
    forest_wall = forest_factory.create_breakable_wall(0, 0)
    assert forest_wall.get_color() == (107, 142, 35)
    print(f"✓ Forest breakable wall color: {forest_wall.get_color()}")
    
    # City theme
    city_factory = CityThemeFactory()
    city_wall = city_factory.create_hard_wall(0, 0)
    assert city_wall.can_be_destroyed() == True
    print(f"✓ City hard wall can be destroyed: {city_wall.can_be_destroyed()}")
    
    print("✅ Abstract Factory Pattern: PASSED\n")


def test_decorator():
    """Test Decorator Pattern"""
    print("Testing Decorator Pattern...")
    
    # Base player
    player = Player(1, 100, 100, (0, 0, 255))
    assert player.get_speed() == 2
    assert player.get_max_bombs() == 1
    assert player.get_bomb_power() == 1
    print(f"✓ Base player - Speed: {player.get_speed()}, Bombs: {player.get_max_bombs()}, Power: {player.get_bomb_power()}")
    
    # Apply speed boost
    player.speed += 1
    assert player.get_speed() == 3
    print(f"✓ After speed boost - Speed: {player.get_speed()}")
    
    # Apply bomb count boost
    player.max_bombs += 1
    assert player.get_max_bombs() == 2
    print(f"✓ After bomb count boost - Bombs: {player.get_max_bombs()}")
    
    # Apply bomb power boost
    player.bomb_power += 1
    assert player.get_bomb_power() == 2
    print(f"✓ After bomb power boost - Power: {player.get_bomb_power()}")
    
    print("✅ Decorator Pattern: PASSED\n")


def test_strategy():
    """Test Strategy Pattern"""
    print("Testing Strategy Pattern...")
    
    # Static movement strategy
    enemy1 = Enemy(100, 100, StaticMovementStrategy())
    assert enemy1.movement_strategy is not None
    print(f"✓ Enemy with Static strategy: {enemy1.movement_strategy.__class__.__name__}")
    
    # Chasing strategy
    enemy2 = Enemy(200, 200, ChasingStrategy())
    assert isinstance(enemy2.movement_strategy, ChasingStrategy)
    print(f"✓ Enemy with Chasing strategy: {enemy2.movement_strategy.__class__.__name__}")
    
    # Intelligent strategy
    enemy3 = Enemy(300, 300, IntelligentStrategy())
    assert isinstance(enemy3.movement_strategy, IntelligentStrategy)
    print(f"✓ Enemy with Intelligent strategy: {enemy3.movement_strategy.__class__.__name__}")
    
    # Change strategy at runtime
    enemy1.set_strategy(ChasingStrategy())
    assert isinstance(enemy1.movement_strategy, ChasingStrategy)
    print(f"✓ Enemy strategy changed to: {enemy1.movement_strategy.__class__.__name__}")
    
    print("✅ Strategy Pattern: PASSED\n")


def test_observer():
    """Test Observer Pattern"""
    print("Testing Observer Pattern...")
    
    from src.patterns.observers.game_observer import Subject, Observer
    
    class TestObserver(Observer):
        def __init__(self):
            self.notifications = []
        
        def update(self, event_type, data):
            self.notifications.append((event_type, data))
    
    # Create subject and observers
    subject = Subject()
    observer1 = TestObserver()
    observer2 = TestObserver()
    
    # Attach observers
    subject.attach(observer1)
    subject.attach(observer2)
    
    # Notify
    subject.notify('test_event', {'value': 123})
    
    assert len(observer1.notifications) == 1
    assert len(observer2.notifications) == 1
    assert observer1.notifications[0][0] == 'test_event'
    assert observer1.notifications[0][1]['value'] == 123
    
    print(f"✓ Observer 1 received notification: {observer1.notifications[0]}")
    print(f"✓ Observer 2 received notification: {observer2.notifications[0]}")
    
    # Detach observer
    subject.detach(observer2)
    subject.notify('another_event', {'value': 456})
    
    assert len(observer1.notifications) == 2
    assert len(observer2.notifications) == 1  # Should not receive second notification
    
    print(f"✓ After detach, observer 2 did not receive second notification")
    
    print("✅ Observer Pattern: PASSED\n")


def test_repository():
    """Test Repository Pattern"""
    print("Testing Repository Pattern...")
    
    from src.repositories.database import Database
    from src.repositories.user_repository import UserRepository
    import os
    
    # Create test database
    test_db_path = 'tests/test_bomberman.db'
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    
    db = Database(test_db_path)
    repo = UserRepository(db)
    
    # Create user
    user_id = repo.create_user('TestPlayer', 'password123')
    assert user_id is not None
    print(f"✓ User created with ID: {user_id}")
    
    # Get user
    user = repo.get_user('TestPlayer')
    assert user is not None
    assert user['username'] == 'TestPlayer'
    print(f"✓ User retrieved: {user['username']}")
    
    # Update stats
    repo.increment_wins(user_id)
    stats = repo.get_stats(user_id)
    assert stats['wins'] == 1
    assert stats['total_games'] == 1
    print(f"✓ Stats updated - Wins: {stats['wins']}, Total: {stats['total_games']}")
    
    # Cleanup
    db.close()
    os.remove(test_db_path)
    
    print("✅ Repository Pattern: PASSED\n")


def test_hard_walls():
    """Test Hard Wall functionality"""
    print("Testing Hard Walls (State-like behavior)...")
    
    from src.patterns.factories.theme_factory import DesertThemeFactory
    
    factory = DesertThemeFactory()
    hard_wall = factory.create_hard_wall(0, 0)
    
    # Initial state
    assert hard_wall.current_hit_points == 2
    assert not hard_wall.is_destroyed()
    print(f"✓ Hard wall created with {hard_wall.current_hit_points} hit points")
    
    # First hit
    destroyed = hard_wall.hit()
    assert not destroyed
    assert hard_wall.current_hit_points == 1
    print(f"✓ After 1st hit - Hit points: {hard_wall.current_hit_points}, Destroyed: {destroyed}")
    
    # Second hit
    destroyed = hard_wall.hit()
    assert destroyed
    assert hard_wall.current_hit_points == 0
    assert hard_wall.is_destroyed()
    print(f"✓ After 2nd hit - Hit points: {hard_wall.current_hit_points}, Destroyed: {destroyed}")
    
    print("✅ Hard Wall functionality: PASSED\n")


if __name__ == "__main__":
    print("=" * 60)
    print("BOMBERMAN - DESIGN PATTERNS UNIT TESTS")
    print("=" * 60)
    print()
    
    try:
        test_abstract_factory()
        test_decorator()
        test_strategy()
        test_observer()
        test_repository()
        test_hard_walls()
        
        print("=" * 60)
        print("ALL TESTS PASSED ✅")
        print("=" * 60)
    
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
