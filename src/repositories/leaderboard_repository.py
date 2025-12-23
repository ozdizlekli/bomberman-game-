"""
Repository Pattern - Leaderboard Repository
Handles leaderboard/high score operations
"""


class LeaderboardRepository:
    """Repository for leaderboard operations"""
    
    def __init__(self, database):
        self.db = database
    
    def get_top_scores(self, limit=10):
        """Get top scores"""
        cursor = self.db.get_cursor()
        cursor.execute('''
            SELECT u.username, l.score, l.achieved_at
            FROM leaderboard l
            JOIN users u ON l.user_id = u.id
            ORDER BY l.score DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_user_best_score(self, user_id):
        """Get user's best score"""
        cursor = self.db.get_cursor()
        cursor.execute('''
            SELECT MAX(score) as best_score
            FROM leaderboard
            WHERE user_id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        if row and row['best_score']:
            return row['best_score']
        return 0
    
    def add_score(self, user_id, score):
        """Add a new score entry"""
        cursor = self.db.get_cursor()
        cursor.execute(
            'INSERT INTO leaderboard (user_id, score) VALUES (?, ?)',
            (user_id, score)
        )
        self.db.commit()
    
    def get_user_rank(self, user_id):
        """Get user's rank on leaderboard"""
        best_score = self.get_user_best_score(user_id)
        
        cursor = self.db.get_cursor()
        cursor.execute('''
            SELECT COUNT(DISTINCT user_id) + 1 as rank
            FROM leaderboard
            WHERE score > ?
        ''', (best_score,))
        
        row = cursor.fetchone()
        if row:
            return row['rank']
        return None
    
    def get_total_players(self):
        """Get total number of players"""
        cursor = self.db.get_cursor()
        cursor.execute('SELECT COUNT(*) as count FROM users')
        row = cursor.fetchone()
        
        if row:
            return row['count']
        return 0
