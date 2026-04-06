from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, Dict, Any

class GeoData(BaseModel):
    id: int
    type: str
    latitude: float
    longitude: float
    timestamp: datetime
    # Read the SQLAlchemy attribute `meta_data` but expose it as `metadata` in JSON.
    metadata: Optional[Dict[str, Any]] = Field(default=None, validation_alias="meta_data")

    model_config = ConfigDict(from_attributes=True)
