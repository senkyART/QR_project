# ticket_ws.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from websocket.queue_socket import manager

ws_router = APIRouter()


# Endpoint WebSocket pour suivre la file
@ws_router.websocket("/ws/service/{service_id}/client/{client_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    service_id: str,
    client_id: str
):
    """
    Each client opens this WebSocket to receive personalized queue notifications.

    Args:
        websocket: WebSocket connection
        service_id: UUID of the service (string)
        client_id: Unique identifier for the client (string)
    """
    await manager.connect(websocket, client_id, service_id)
    try:
        while True:
            # Client can send keep-alive messages or notifications
            data = await websocket.receive_text()
            print(f"Message received from client {client_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(client_id, service_id)
        print(f"Client {client_id} disconnected from service {service_id}")