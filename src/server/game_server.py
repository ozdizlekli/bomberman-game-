"""
WebSocket Game Server
Handles multiplayer communication
"""
import asyncio
import websockets
import json


class GameServer:
    """WebSocket server for multiplayer game"""
    
    def __init__(self, host="localhost", port=8765):
        self.host = host
        self.port = port
        self.clients = {}  # websocket -> player_id
        self.player_counter = 0
        self.game_state = {}
    
    async def handle_client(self, websocket, path):
        """Handle client connection"""
        # Assign player ID
        self.player_counter += 1
        player_id = self.player_counter
        self.clients[websocket] = player_id
        
        print(f"Player {player_id} connected from {websocket.remote_address}")
        
        # Send player ID to client
        await websocket.send(json.dumps({
            'type': 'player_id',
            'player_id': player_id
        }))
        
        try:
            # Listen for messages
            async for message in websocket:
                await self.handle_message(websocket, message)
        
        except websockets.exceptions.ConnectionClosed:
            print(f"Player {player_id} disconnected")
        
        finally:
            # Remove client
            if websocket in self.clients:
                del self.clients[websocket]
    
    async def handle_message(self, sender_ws, message):
        """Handle message from client"""
        try:
            data = json.loads(message)
            message_type = data.get('type')
            
            # Broadcast to all other clients
            await self.broadcast(sender_ws, data)
        
        except Exception as e:
            print(f"Error handling message: {e}")
    
    async def broadcast(self, sender_ws, data):
        """Broadcast message to all clients except sender"""
        if not self.clients:
            return
        
        message = json.dumps(data)
        
        # Send to all clients except sender
        for client_ws in self.clients:
            if client_ws != sender_ws:
                try:
                    await client_ws.send(message)
                except Exception as e:
                    print(f"Error broadcasting to client: {e}")
    
    async def start(self):
        """Start WebSocket server"""
        print(f"Starting game server on {self.host}:{self.port}")
        
        async with websockets.serve(self.handle_client, self.host, self.port):
            print(f"Game server running on ws://{self.host}:{self.port}")
            await asyncio.Future()  # Run forever


def main():
    """Main server entry point"""
    server = GameServer()
    
    try:
        asyncio.run(server.start())
    except KeyboardInterrupt:
        print("\nServer stopped")


if __name__ == "__main__":
    main()
