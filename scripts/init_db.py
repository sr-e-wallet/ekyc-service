"""
Script to initialize the database.
Creates all tables and optionally seeds initial data.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import init_db, engine
from app.models import User, Document, FaceVerification, Verification
from loguru import logger


def init_database():
    """Initialize database tables."""
    logger.info("Initializing database...")
    
    try:
        init_db()
        logger.info("Database initialized successfully")
        
        # Show created tables
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        logger.info("Created tables:")
        for table in tables:
            logger.info(f"  - {table}")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    init_database()
