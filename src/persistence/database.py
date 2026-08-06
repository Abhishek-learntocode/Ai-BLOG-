from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from src.config import Config

# Create SQLite engine with check_same_thread=False for multi-threaded FastAPI / Streamlit access
engine = create_engine(
    Config.DATABASE_URL,
    connect_args={"check_same_thread": False} if Config.DATABASE_URL.startswith("sqlite") else {},
    echo=False
)

Base = declarative_base()


def init_db() -> None:
    """Creates database tables for all registered ORM entities if they do not exist."""
    # Import ORM models so they are registered with Base.metadata
    import src.persistence.models  # noqa: F401
    Base.metadata.create_all(bind=engine)

    # Lightweight SQLite schema auto-migration for V11 column updates
    try:
        from sqlalchemy import inspect, text
        inspector = inspect(engine)
        if inspector.has_table("documents"):
            columns = [c["name"] for c in inspector.get_columns("documents")]
            if "sections_json" not in columns:
                with engine.connect() as conn:
                    conn.execute(text("ALTER TABLE documents ADD COLUMN sections_json TEXT"))
                    conn.commit()
    except Exception:
        pass
