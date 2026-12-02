from contextlib import closing
from database.connection import get_connection
from models.medication import Medication


def create_medications_table():
    """Create the Medications table."""

    with closing(get_connection()) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS Medications (
                medication_id INTEGER PRIMARY KEY,
                pet_id INTEGER NOT NULL,
                medication_name TEXT NOT NULL
                    CHECK (TRIM(medication_name) <> ''),
                dosage TEXT NOT NULL
                    CHECK (TRIM(dosage) <> ''),
                frequency TEXT NOT NULL
                    CHECK (TRIM(frequency) <> ''),
                start_date TEXT NOT NULL,
                end_date TEXT,
                notes TEXT,
                FOREIGN KEY (pet_id)
                    REFERENCES Pets(pet_id)
            )
        """)
        conn.commit()


def add_medication(medication):
    """Add a new medication record."""

    medication.validate()

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            INSERT INTO Medications (
                pet_id, medication_name, dosage,
                frequency, start_date, end_date, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            medication.pet_id,
            medication.medication_name,
            medication.dosage,
            medication.frequency,
            medication.start_date,
            medication.end_date,
            medication.notes
        ))

        conn.commit()
        medication.medication_id = cursor.lastrowid

        return medication.medication_id


def get_medications_by_pet(pet_id):
    """Retrieve medications for a selected pet."""

    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT * FROM Medications
            WHERE pet_id = ?
            ORDER BY start_date DESC,
                     medication_id DESC
        """, (pet_id,)).fetchall()

        return [Medication(**dict(row)) for row in rows]


def get_medication_by_id(medication_id):
    """Retrieve one medication record."""

    with closing(get_connection()) as conn:
        row = conn.execute("""
            SELECT * FROM Medications
            WHERE medication_id = ?
        """, (medication_id,)).fetchone()

        if row is None:
            return None

        return Medication(**dict(row))


def update_medication(medication):
    """Update an existing medication."""

    medication.validate()

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            UPDATE Medications
            SET medication_name = ?,
                dosage = ?,
                frequency = ?,
                start_date = ?,
                end_date = ?,
                notes = ?
            WHERE medication_id = ?
                AND pet_id = ?
        """, (
            medication.medication_name,
            medication.dosage,
            medication.frequency,
            medication.start_date,
            medication.end_date,
            medication.notes,
            medication.medication_id,
            medication.pet_id
        ))

        conn.commit()

        return cursor.rowcount > 0


def delete_medication(medication_id):
    """Delete a medication record."""

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            DELETE FROM Medications
            WHERE medication_id = ?
        """, (medication_id,))

        conn.commit()

        return cursor.rowcount > 0