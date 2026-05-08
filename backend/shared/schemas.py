from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List, Optional, Any

class PredictionRequest(BaseModel):
    features: List[float] | dict

class PredictionResponse(BaseModel):
    event_id: str
    prediction: str
    confidence: float
    severity: str
    tx_hash: Optional[str] = None

class Event(BaseModel):
    event_id: str
    timestamp: datetime
    source_ip_hash: Optional[str] = None
    prediction: str
    confidence: float
    severity: str
    raw_features: List[float] | dict
    tx_hash: Optional[str] = None
    chain_event_hash: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
