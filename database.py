import os

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

# Prefer an explicit environment variable in deployments.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres@localhost/geoview_db")

# Try the requested connection string first, then fall back to the local OS user.
_database_urls = [DATABASE_URL]
if DATABASE_URL == "postgresql://postgres@localhost/geoview_db":
    _database_urls.append("postgresql:///geoview_db")

engine = None
last_error = None

for candidate_url in _database_urls:
    try:
        candidate_engine = create_engine(candidate_url)
        with candidate_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        engine = candidate_engine
        DATABASE_URL = candidate_url
        break
    except Exception as exc:
        last_error = exc

if engine is None:
    raise last_error

# Create a session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our database models
Base = declarative_base()


def init_db():
    """
    Create the table if it does not exist and seed a few sample rows
    so `/api/data` has real data on a fresh database.
    """
    import models.db  # Ensure SQLAlchemy model metadata is registered.

    Base.metadata.create_all(bind=engine)

    with engine.begin() as connection:
        row_count = connection.execute(text("SELECT COUNT(*) FROM datapoints")).scalar() or 0
        if row_count == 0:
            connection.execute(
                text(
                    """
                    INSERT INTO datapoints (type, latitude, longitude, timestamp, metadata)
                    VALUES
                        ('flight', 25.276987, 55.296249, '2026-01-01 10:00:00', '{"flight_number": "EK1", "altitude": 35000}'),
                        ('ship', 25.204800, 55.270800, '2026-01-01 10:05:00', '{"mmsi": "123456789", "speed_knots": 14.2}'),
                        ('satellite', 25.300000, 55.300000, '2026-01-01 10:10:00', '{"norad_id": "25544", "name": "ISS"}')
                    """
                )
            )

# Dependency to get the database session in our routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
