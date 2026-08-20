from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings
from app.core.logging import logger

Base = declarative_base()

database_url = settings.DATABASE_URL
if database_url.startswith("sqlite"):
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
else:
    engine = create_engine(database_url, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Import models and create all database tables."""
    import app.models.db_models  # noqa: F401
    Base.metadata.create_all(bind=engine)

def check_db_connection() -> bool:
    """Verify active database connectivity and ensure tables are initialized."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        init_db()
        return True
    except Exception as e:
        logger.warning(f"Database connection check failed: {str(e)}")
        return False
