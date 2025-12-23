"""
Observer Pattern - Game State Observer
Notifies observers when game state changes
"""
from abc import ABC, abstractmethod


class Observer(ABC):
    """Abstract Observer"""
    
    @abstractmethod
    def update(self, event_type, data):
        """Called when subject state changes"""
        pass


class Subject:
    """Subject that notifies observers"""
    
    def __init__(self):
        self._observers = []
    
    def attach(self, observer):
        """Attach an observer"""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer):
        """Detach an observer"""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self, event_type, data=None):
        """Notify all observers"""
        for observer in self._observers:
            observer.update(event_type, data)


class NetworkObserver(Observer):
    """Observer that sends updates to network"""
    
    def __init__(self, network_controller):
        self.network_controller = network_controller
    
    def update(self, event_type, data):
        """Send game state update over network"""
        if self.network_controller:
            self.network_controller.send_game_update(event_type, data)


class DatabaseObserver(Observer):
    """Observer that updates database"""
    
    def __init__(self, repository):
        self.repository = repository
    
    def update(self, event_type, data):
        """Update database when game events occur"""
        if event_type == 'game_over':
            winner_id = data.get('winner_id')
            loser_id = data.get('loser_id')
            
            if winner_id:
                self.repository.increment_wins(winner_id)
            if loser_id:
                self.repository.increment_losses(loser_id)
            
            print(f"Database updated: Winner={winner_id}, Loser={loser_id}")
        
        elif event_type == 'score_update':
            player_id = data.get('player_id')
            score = data.get('score')
            if player_id and score:
                self.repository.update_score(player_id, score)


class UIObserver(Observer):
    """Observer that updates UI elements"""
    
    def __init__(self):
        self.messages = []
    
    def update(self, event_type, data):
        """Update UI based on game events"""
        if event_type == 'player_died':
            player_id = data.get('player_id')
            self.messages.append(f"Player {player_id} died!")
        
        elif event_type == 'bomb_exploded':
            self.messages.append("Bomb exploded!")
        
        elif event_type == 'powerup_collected':
            powerup_type = data.get('type')
            self.messages.append(f"Power-up collected: {powerup_type}")
        
        elif event_type == 'game_over':
            winner_id = data.get('winner_id')
            self.messages.append(f"Game Over! Winner: Player {winner_id}")
    
    def get_recent_messages(self, count=5):
        """Get recent messages"""
        return self.messages[-count:]
    
    def clear_messages(self):
        """Clear all messages"""
        self.messages.clear()
