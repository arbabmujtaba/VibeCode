from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.geo import GeoData
from services.geo_service import get_geo_data

router = APIRouter()

@router.get("/data", response_model=list[GeoData])
def get_data(db: Session = Depends(get_db)):
    return get_geo_data(db)
