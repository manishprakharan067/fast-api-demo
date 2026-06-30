from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .config import settings

DATABASE_URL = settings.database_url

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# You have:

# "psycopg[binary]>=3.3.4",

# which means you're using psycopg v3, not psycopg2.

# So your DATABASE_URL should be:

# DATABASE_URL = "postgresql+psycopg://username:password@localhost:5432/dbname"

# NOT

# DATABASE_URL = "postgresql://username:password@localhost:5432/dbname"

# or

# DATABASE_URL = "postgresql+psycopg2://..."
