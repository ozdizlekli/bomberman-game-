"""
Repository Pattern - User Repository
Handles user-related database operations
"""


class UserRepository:
    """Repository for user operations"""
    
    def __init__(self, database):
        self.db = database
    
    def create_user(self, username, password):
        """Create a new user"""
        try:
            cursor = self.db.get_cursor()
            password_hash = self.db.hash_password(password)
            
            cursor.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                (username, password_hash)
            )
            self.db.commit()
            
            user_id = cursor.lastrowid
            
            # Create default game stats
            cursor.execute(
                'INSERT INTO game_stats (user_id) VALUES (?)',
                (user_id,)
            )
            
            # Create default preferences
            cursor.execute(
                'INSERT INTO preferences (user_id) VALUES (?)',
                (user_id,)
            )
            
            self.db.commit()
            print(f"User '{username}' created with ID {user_id}")
            return user_id
        
        except Exception as e:
            print(f"Error creating user: {e}")
            return None
    
    def get_user(self, username):
        """Get user by username"""
        cursor = self.db.get_cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        cursor = self.db.get_cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def authenticate(self, username, password):
        """Authenticate user"""
        user = self.get_user(username)
        
        if user:
            password_hash = self.db.hash_password(password)
            if user['password_hash'] == password_hash:
                return user
        
        return None
    
    def get_or_create_guest(self, guest_id):
        """Get or create guest user"""
        username = f"Guest_{guest_id}"
        user = self.get_user(username)
        
        if not user:
            self.create_user(username, "guest")
            user = self.get_user(username)
        
        return user
    
    def increment_wins(self, user_id):
        """Increment user wins"""
        cursor = self.db.get_cursor()
        cursor.execute('''
            UPDATE game_stats 
            SET wins = wins + 1, total_games = total_games + 1 
            WHERE user_id = ?
        ''', (user_id,))
        self.db.commit()
    
    def increment_losses(self, user_id):
        """Increment user losses"""
        cursor = self.db.get_cursor()
        cursor.execute('''
            UPDATE game_stats 
            SET losses = losses + 1, total_games = total_games + 1 
            WHERE user_id = ?
        ''', (user_id,))
        self.db.commit()
    
    def get_stats(self, user_id):
        """Get user statistics"""
        cursor = self.db.get_cursor()
        cursor.execute('SELECT * FROM game_stats WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def update_score(self, user_id, score):
        """Update user score"""
        cursor = self.db.get_cursor()
        cursor.execute(
            'INSERT INTO leaderboard (user_id, score) VALUES (?, ?)',
            (user_id, score)
        )
        self.db.commit()
    
    def get_preference(self, user_id, key):
        """Get user preference"""
        cursor = self.db.get_cursor()
        cursor.execute(f'SELECT {key} FROM preferences WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        
        if row:
            return row[0]
        return None
    
    def set_preference(self, user_id, key, value):
        """Set user preference"""
        cursor = self.db.get_cursor()
        cursor.execute(
            f'UPDATE preferences SET {key} = ? WHERE user_id = ?',
            (value, user_id)
        )
        self.db.commit()
