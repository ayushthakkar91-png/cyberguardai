import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Get the path to backend/.env (2 levels up from backend/database/db.py)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "threat_detection")

import certifi

client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
db = client[MONGO_DB]

def get_db():
    return db

def get_events_collection():
    return db["events"]

def get_stats_collection():
    return db["stats"]