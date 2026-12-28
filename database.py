import os
import ssl
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

DATABASE_URL = URL.create(
    drivername="postgresql+pg8000",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

connect_args = {}

if os.getenv("DB_SSL", "false").lower() == "true":
    connect_args["ssl_context"] = ssl.create_default_context()

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

if __name__ == "__main__":
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        print("PostgreSQL connected successfully!")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
