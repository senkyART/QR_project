from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import os

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "QR_fileatt")
DB_PORT = os.getenv("DB_PORT", "3306")

URL = "mysql+mysqlconnector://" + DB_USER + ':' + DB_PASSWORD + '@localhost:' + DB_PORT + '/' + DB_NAME

engine = create_engine(URL, echo=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()