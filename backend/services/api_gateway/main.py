import os
import time
import uuid
from datetime import datetime
from typing import List

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from database.db import get_events_collection, get_stats_collection
from ml.predictor import predictor
try:
    if os.getenv("CHAIN_ENABLED", "false") == "true":
        from services.blockchain.logger import blockchain_logger
    else:
        blockchain_logger = None
except ImportError:
    blockchain_logger = None
from shared.schemas import PredictionRequest, PredictionResponse, Event
from shared.utils import hash_event, hash_data

app = FastAPI(title="Cyber Threat Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Cyber Threat Detection API is running"}

@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest):
    event_id = str(uuid.uuid4())
    timestamp = datetime.utcnow()
    
    # Run Prediction
    try:
        label, confidence, severity = predictor.predict(request.features)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Construct Event
    event_data = {
        "event_id": event_id,
        "timestamp": timestamp,
        "prediction": label,
        "confidence": confidence,
        "severity": severity,
        "raw_features": request.features,
        "chain_event_hash": None,
        "tx_hash": None
    }
    
    # Blockchain Logging (if enabled)
    if blockchain_logger:
        # Create canonical hash for blockchain
        chain_hash = hash_event(event_data)
        event_data["chain_event_hash"] = chain_hash
        
        # Log to blockchain
        tx_hash = blockchain_logger.log_event(event_id, chain_hash, int(timestamp.timestamp()))
        event_data["tx_hash"] = tx_hash

    # Save to MongoDB
    events_col = get_events_collection()
    events_col.insert_one(event_data)

    return PredictionResponse(
        event_id=event_id,
        prediction=label,
        confidence=confidence,
        severity=severity,
        tx_hash=event_data.get("tx_hash")
    )

@app.get("/events", response_model=List[Event])
def get_events(limit: int = 50):
    events_col = get_events_collection()
    docs = list(events_col.find().sort("timestamp", -1).limit(limit))
    for doc in docs:
        doc.pop("_id", None)
    return docs

@app.get("/verify/{event_id}")
def verify_event(event_id: str):
    events_col = get_events_collection()
    event = events_col.find_one({"event_id": event_id})
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    stored_hash = event.get("chain_event_hash")

    # If blockchain is enabled, compare with on-chain hash
    if blockchain_logger and stored_hash:
        chain_hash = blockchain_logger.get_event_hash(event_id)
        
        if not chain_hash:
            return {"status": "MISSING_ON_CHAIN", "detail": "Event ID not found in smart contract"}

        if stored_hash == chain_hash:
            return {"status": "VERIFIED", "chain_hash": chain_hash}
        else:
            return {"status": "TAMPERED", "stored_hash": stored_hash, "chain_hash": chain_hash}
    
    # Fallback: recompute hash from event data and compare with stored hash
    if stored_hash:
        recomputed = hash_event(event)
        if stored_hash == recomputed:
            return {"status": "VERIFIED", "chain_hash": stored_hash}
        else:
            return {"status": "TAMPERED", "stored_hash": stored_hash, "chain_hash": recomputed}
    
    # No hash at all — generate one now for future verification
    new_hash = hash_event(event)
    events_col.update_one({"event_id": event_id}, {"$set": {"chain_event_hash": new_hash}})
    return {"status": "VERIFIED", "chain_hash": new_hash, "detail": "Hash generated and stored for future verification"}


@app.post("/tamper/{event_id}")
def tamper_event(event_id: str):
    """DEMO ONLY: Simulate a hacker modifying the database record."""
    events_col = get_events_collection()
    event = events_col.find_one({"event_id": event_id})
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # First ensure the event has a valid hash to compare against
    if not event.get("chain_event_hash"):
        original_hash = hash_event(event)
        events_col.update_one({"event_id": event_id}, {"$set": {"chain_event_hash": original_hash}})
    
    # Now "tamper" — change the prediction to something different
    original_pred = event.get("prediction", "Normal")
    tampered_pred = "Normal" if original_pred != "Normal" else "DDoS"
    
    events_col.update_one(
        {"event_id": event_id},
        {"$set": {
            "prediction": tampered_pred,
            "severity": "Critical" if tampered_pred != "Normal" else "Low",
            "tampered": True,
        }}
    )
    
    return {
        "status": "TAMPERED",
        "event_id": event_id,
        "original_prediction": original_pred,
        "tampered_prediction": tampered_pred,
        "detail": "Database record modified! The stored hash no longer matches the data. Try verifying now."
    }


@app.get("/stats")
def get_stats():
    events_col = get_events_collection()
    total = events_col.count_documents({})
    
    pipeline = [
        {"$group": {"_id": "$prediction", "count": {"$sum": 1}}}
    ]
    by_type = {doc["_id"]: doc["count"] for doc in events_col.aggregate(pipeline)}
    
    return {"total_events": total, "by_type": by_type}
