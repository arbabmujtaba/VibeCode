from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from database import Base

class Datapoint(Base):
    __tablename__ = "datapoints"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timestamp = Column(DateTime, index=True, nullable=False)
    
    # 'metadata' is a reserved keyword in SQLAlchemy's Base class, 
    # so we name the attribute 'meta_data' but map it to the 'metadata' column in the DB.
    meta_data = Column("metadata", JSONB, nullable=True)
