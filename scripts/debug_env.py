import os
from dotenv import load_dotenv

# Path logic same as db.py
BASE_DIR = os.path.abspath("backend")
ENV_PATH = os.path.join(BASE_DIR, ".env")

print(f"Checking .env at: {ENV_PATH}")
if os.path.exists(ENV_PATH):
    print("✅ File exists!")
    with open(ENV_PATH, "r") as f:
        print("--- FILE CONTENT START ---")
        print(f.read())
        print("--- FILE CONTENT END ---")
else:
    print("❌ File NOT found!")

load_dotenv(ENV_PATH)
print(f"MONGO_URI from env: {os.getenv('MONGO_URI')}")
