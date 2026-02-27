from fastapi import FastAPI
from database import engine, Base
import uvicorn
from models import service  # important pour que SQLAlchemy voie le modèle

def init_db():
    Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="File_att",
    version="1.0"
)

if __name__ == "__main__":
    init_db()
    uvicorn.run("main:app",
        host="0.0.0.0",
        port=8000,
        reload=True)
