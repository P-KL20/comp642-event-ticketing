# Retrieve database settings (addresses and passwords) from environment
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env") # get DB contents

DATABASE_URL = os.environ["DATABASE_URL"] # fails here if no contents were successfully retrieved from .env load
MONGO_URL = os.environ["MONGO_URL"]
MONGO_DB = os.getenv("MONGO_DB", "ticketing")

CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "120"))
