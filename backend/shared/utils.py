import hashlib
import json

def hash_data(data: str) -> str:
    """Returns SHA-256 hash of the input string."""
    return hashlib.sha256(data.encode()).hexdigest()

def hash_event(event_data: dict) -> str:
    """Canonicalizes and hashes event dictionary."""
    # Ensure consistent ordering and string representation
    canonical = json.dumps(event_data, sort_keys=True, default=str)
    return hash_data(canonical)
