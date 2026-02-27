# queue_socket.py
from typing import Dict
from fastapi import WebSocket
import asyncio

class ConnectionManager:
    def __init__(self):
        # Chaque client_id a son websocket
        self.active_connections: Dict[str, WebSocket] = {}  # client_id -> websocket
        # Pour broadcast par service (optionnel)
        self.service_connections: Dict[int, set] = {}  # service_id -> set(client_id)

    #  Connexion d'un client 
    async def connect(self, websocket: WebSocket, client_id: str, service_id: int):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        if service_id not in self.service_connections:
            self.service_connections[service_id] = set()
        self.service_connections[service_id].add(client_id)
        print(f"Client {client_id} connecté au service {service_id}")

    #  Déconnexion 
    def disconnect(self, client_id: str, service_id: int):
        if client_id in self.active_connections:
            self.active_connections.pop(client_id)
        if service_id in self.service_connections:
            self.service_connections[service_id].discard(client_id)
        print(f"Client {client_id} déconnecté du service {service_id}")

    #  Envoi à un client spécifique 
    async def send_to_client(self, client_id: str, message: dict):
        websocket = self.active_connections.get(client_id)
        if websocket:
            try:
                await websocket.send_json(message)
            except Exception as e:
                print(f"Erreur en envoyant au client {client_id}: {e}")

    #  Broadcast à tous les clients d’un service 
    async def broadcast(self, service_id: int, message: dict):
        clients = self.service_connections.get(service_id, set())
        for client_id in clients:
            await self.send_to_client(client_id, message)


#  Instance du manager global 
manager = ConnectionManager()


# -------------------------
# Exemple d'utilisation dans mon endpoint
# -------------------------
# import asyncio
# asyncio.create_task(manager.send_to_client(client_id, message))
# asyncio.create_task(manager.broadcast(service_id, message))