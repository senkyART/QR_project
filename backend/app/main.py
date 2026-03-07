from fastapi import FastAPI
from database import engine, Base
import uvicorn
from models import service , ticket , token  # type: ignore  # noqa - SQLAlchemy model registration
from routes.ticket_routes import  ticket_router
from routes.auth_routes import auth_router
from routes.tickets_ws import ws_router
from routes.qr_routes import qr_router
from routes.counter_routes import counter_router
from routes.staff_routes import staff_router

def init_db():
    Base.metadata.create_all(bind=engine)

app= FastAPI(title="File_att API",version = "2.0")
app.include_router(auth_router)
app.include_router(ws_router)
app.include_router(ticket_router)
app.include_router(qr_router)
app.include_router(counter_router)
app.include_router(staff_router)
if __name__ == "__main__":
    init_db()
    uvicorn.run("main:app",
        host="0.0.0.0",
        port=8000,
        reload=True)
