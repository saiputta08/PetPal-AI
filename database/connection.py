import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "petpal.db"


def get_connection():
    """Connect to the PetPal SQLite database."""
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.row_factory = sqlite3.Row
    return connection