"""
Network Controller - Handles WebSocket communication
"""
import asyncio
import websockets
import json


class NetworkController:
    """Handles network communication"""
    
    def __init__(self, server_url="ws://localhost:8765"):
        self.server_url = server_url
        self.websocket = None
        self.connected = False
        self.player_id = None
        self.game_controller = None
    
    async def connect(self):
        """Connect to game server"""
        try:
            self.websocket = await websockets.connect(self.server_url)
            self.connected = True
            print(f"Connected to server: {self.server_url}")
            
            # Receive player ID
            message = await self.websocket.recv()
            data = json.loads(message)
            
            if data['type'] == 'player_id':
                self.player_id = data['player_id']
                print(f"Assigned player ID: {self.player_id}")
            
            return True
        
        except Exception as e:
            print(f"Failed to connect to server: {e}")
            self.connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from server"""
        if self.websocket:
            await self.websocket.close()
            self.connected = False
            print("Disconnected from server")
    
    def send_game_update(self, event_type, data):
        """Send game update to server (called by Observer)"""
        if not self.connected:
            return
        
        message = {
            'type': event_type,
            'data': data,
            'player_id': self.player_id
        }
        
        # Send asynchronously
        asyncio.create_task(self._send_message(message))
    
    def send_player_move(self, player):
        """Send player movement"""
        if not self.connected:
            return
        
        message = {
            'type': 'player_move',
            'player_id': player.id,
            'x': player.x,
            'y': player.y,
            'direction': player.direction
        }
        
        asyncio.create_task(self._send_message(message))
    
    def send_bomb_placed(self, player):
        """Send bomb placement"""
        if not self.connected:
            return
        
        grid_x, grid_y = player.get_grid_position(40)  # Assuming cell_size = 40
        
        message = {
            'type': 'bomb_placed',
            'player_id': player.id,
            'grid_x': grid_x,
            'grid_y': grid_y,
            'power': player.get_bomb_power()
        }
        
        asyncio.create_task(self._send_message(message))
    
    async def _send_message(self, message):
        """Send message to server"""
        if self.websocket and self.connected:
            try:
                await self.websocket.send(json.dumps(message))
            except Exception as e:
                print(f"Error sending message: {e}")
    
    async def receive_updates(self):
        """Receive updates from server"""
        try:
            async for message in self.websocket:
                data = json.loads(message)
                self.handle_server_message(data)
        
        except websockets.exceptions.ConnectionClosed:
            print("Connection to server closed")
            self.connected = False
        
        except Exception as e:
            print(f"Error receiving updates: {e}")
    
    def handle_server_message(self, data):
        """Handle message from server"""
        message_type = data.get('type')
        
        if message_type == 'player_move' and self.game_controller:
            # Update remote player position
            player_id = data.get('player_id')
            
            if player_id != self.player_id:
                # Find player
                for player in self.game_controller.game_state.players:
                    if player.id == player_id:
                        player.x = data.get('x')
                        player.y = data.get('y')
                        player.direction = data.get('direction', 'down')
                        break
        
        elif message_type == 'bomb_placed' and self.game_controller:
            player_id = data.get('player_id')
            
            if player_id != self.player_id:
                # Find player and place bomb
                for player in self.game_controller.game_state.players:
                    if player.id == player_id:
                        self.game_controller.game_state.place_bomb(player)
                        break
        
        elif message_type == 'game_state':
            # Full game state sync
            if self.game_controller:
                # Update game state from server
                pass
    
    def set_game_controller(self, game_controller):
        """Set game controller reference"""
        self.game_controller = game_controller
