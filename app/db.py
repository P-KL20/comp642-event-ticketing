# Establish database connections
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from pymongo import MongoClient
from app import config

@contextmanager
def pg(): # open PostgreSQL connection
    with psycopg.connect(config.DATABASE_URL, row_factory=dict_row, connect_timeout=5) as conn:
        yield conn


_mongo = MongoClient(config.MONGO_URL, serverSelectionTimeoutMS=4000)

def mongo_db(): # mongo connection
    return _mongo[config.MONGO_DB]