from sqlalchemy.orm import Session
from models.db import Datapoint

def get_geo_data(db: Session, limit: int = 100):
    # Fetch the latest datapoints from the database, ordered by time
    return db.query(Datapoint).order_by(Datapoint.timestamp.desc()).limit(limit).all()
