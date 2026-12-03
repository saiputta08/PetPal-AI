from contextlib import closing

from database.connection import get_connection
from models.health_record import HEALTH_CATEGORIES, HealthRecord


def create_health_records_table():
    """Create the HealthRecords table if it does not exist."""

    categories_sql = ", ".join(f"'{cat}'" for cat in HEALTH_CATEGORIES)

    with closing(get_connection()) as conn:
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS HealthRecords (
                record_id INTEGER PRIMARY KEY,
                pet_id INTEGER NOT NULL,
                category TEXT NOT NULL
                    CHECK (category IN ({categories_sql})),
                record_date TEXT NOT NULL
                    CHECK (TRIM(record_date) <> ''),
                title TEXT NOT NULL
                    CHECK (TRIM(title) <> ''),
                notes TEXT,
                FOREIGN KEY (pet_id)
                    REFERENCES Pets(pet_id)
            )
        """)
        conn.commit()


def add_health_record(record):
    """Add a new health record."""

    record.validate()

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            INSERT INTO HealthRecords (
                pet_id, category, record_date, title, notes
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            record.pet_id,
            record.category,
            record.record_date,
            record.title,
            record.notes
        ))

        conn.commit()
        record.record_id = cursor.lastrowid

        return record.record_id


def get_health_records_by_pet(pet_id):
    """Retrieve health records for a pet with most recent first."""

    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT * FROM HealthRecords
            WHERE pet_id = ?
            ORDER BY record_date DESC, record_id DESC
        """, (pet_id,)).fetchall()

        return [HealthRecord(**dict(row)) for row in rows]


def get_health_record_by_id(record_id):
    """Retrieve one health record by ID."""

    with closing(get_connection()) as conn:
        row = conn.execute("""
            SELECT * FROM HealthRecords
            WHERE record_id = ?
        """, (record_id,)).fetchone()

        if row is None:
            return None

        return HealthRecord(**dict(row))


def update_health_record(record):
    """Update an existing health record."""

    record.validate()

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            UPDATE HealthRecords
            SET category = ?,
                record_date = ?,
                title = ?,
                notes = ?
            WHERE record_id = ?
                AND pet_id = ?
        """, (
            record.category,
            record.record_date,
            record.title,
            record.notes,
            record.record_id,
            record.pet_id
        ))

        conn.commit()

        return cursor.rowcount > 0


def delete_health_record(record_id):
    """Delete a health record."""

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            DELETE FROM HealthRecords
            WHERE record_id = ?
        """, (record_id,))

        conn.commit()

        return cursor.rowcount > 0
