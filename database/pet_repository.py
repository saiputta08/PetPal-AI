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
from models.pet import Pet


def pet_values(pet):
    """Prepare pet information for database operations."""

    pet.validate()

    return (
        pet.name,
        pet.species,
        pet.breed,
        pet.date_of_birth,
        pet.gender,
        pet.weight_kg,
        pet.color,
        pet.photo_path,
        pet.microchip_number or None,
        pet.sterilization_status,
        pet.is_dob_estimated,
        pet.activity_level,
        pet.notes
    )


def row_to_pet(row):
    """Convert a database record into a Pet object."""

    data = dict(row)
    data.pop("created_at", None)
    data.pop("updated_at", None)

    return Pet(**data)


def add_pet(pet):
    """Register a new pet."""

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            INSERT INTO Pets (
                name, species, breed, date_of_birth,
                gender, weight_kg, color, photo_path,
                microchip_number, sterilization_status,
                is_dob_estimated, activity_level, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, pet_values(pet))

        conn.commit()
        pet.pet_id = cursor.lastrowid

        return pet.pet_id


def get_all_pets():
    """Retrieve all registered pets."""

    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT * FROM Pets
            ORDER BY name, pet_id
        """).fetchall()

        return [row_to_pet(row) for row in rows]


def get_pet_by_id(pet_id):
    """Retrieve a specific pet."""

    with closing(get_connection()) as conn:
        row = conn.execute("""
            SELECT * FROM Pets
            WHERE pet_id = ?
        """, (pet_id,)).fetchone()

        return row_to_pet(row) if row else None


def update_pet(pet):
    """Update an existing pet's information."""

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            UPDATE Pets
            SET name = ?,
                species = ?,
                breed = ?,
                date_of_birth = ?,
                gender = ?,
                weight_kg = ?,
                color = ?,
                photo_path = ?,
                microchip_number = ?,
                sterilization_status = ?,
                is_dob_estimated = ?,
                activity_level = ?,
                notes = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE pet_id = ?
        """, pet_values(pet) + (pet.pet_id,))

        conn.commit()

        return cursor.rowcount > 0


def delete_pet(pet_id):
    """Remove a pet from the database."""

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            DELETE FROM Pets
            WHERE pet_id = ?
        """, (pet_id,))

        conn.commit()

        return cursor.rowcount > 0
