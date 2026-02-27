# ticket_ws.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.websocket.queue_socket import manager
from app.database import get_db
from sqlalchemy.orm import Session

router = APIRouter()


# Endpoint WebSocket pour suivre la file
@router.websocket("/ws/service/{service_id}/client/{client_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    service_id: int,
    client_id: str,
    db: Session = Depends(get_db)
):
    """
    Chaque client ouvre cette WebSocket pour recevoir ses notifications personnalisées
    service_id : le service auquel il est connecté
    client_id : l'identifiant unique du client
    """
    await manager.connect(websocket, client_id, service_id)
    try:
        while True:
            # On peut lire des messages si le client envoie quelque chose (optionnel)
            data = await websocket.receive_text()
            print(f"Message reçu du client {client_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(client_id, service_id)