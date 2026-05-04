from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

# Construct DATABASE_URL from individual variables if present, fallback to existing DATABASE_URL
postgres_server = os.getenv("POSTGRES_SERVER", "localhost")
postgres_port = os.getenv("POSTGRES_PORT", "5432")
postgres_db = os.getenv("POSTGRES_DB", "dm_agents")
postgres_user = os.getenv("POSTGRES_USER", "dm_user")
postgres_password = os.getenv("POSTGRES_PASSWORD", "dm_password")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"postgresql://{postgres_user}:{postgres_password}@{postgres_server}:{postgres_port}/{postgres_db}"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
