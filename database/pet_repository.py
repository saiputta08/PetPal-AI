from contextlib import closing
from database.connection import get_connection


def create_pets_table():
    """Create the Pets table if it does not exist."""

    with closing(get_connection()) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS Pets (
                pet_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL CHECK (TRIM(name) <> ''),
                species TEXT NOT NULL CHECK (TRIM(species) <> ''),
                breed TEXT NOT NULL CHECK (TRIM(breed) <> ''),
                date_of_birth TEXT NOT NULL,
                gender TEXT NOT NULL
                    CHECK (gender IN ('Male', 'Female', 'Unknown')),
                weight_kg REAL NOT NULL CHECK (weight_kg > 0),
                color TEXT,
                photo_path TEXT,
                microchip_number TEXT UNIQUE,
                sterilization_status TEXT NOT NULL DEFAULT 'Unknown'
                    CHECK (sterilization_status IN
                    ('Spayed', 'Neutered', 'Intact', 'Unknown')),
                is_dob_estimated INTEGER NOT NULL DEFAULT 0
                    CHECK (is_dob_estimated IN (0, 1)),
                activity_level TEXT NOT NULL DEFAULT 'Unknown'
                    CHECK (activity_level IN
                    ('Low', 'Moderate', 'High', 'Unknown')),
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()