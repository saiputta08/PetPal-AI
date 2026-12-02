from contextlib import closing
from database.connection import get_connection
from models.vaccination import Vaccination


def create_vaccinations_table():
    """Create the Vaccinations table."""

    with closing(get_connection()) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS Vaccinations (
                vaccination_id INTEGER PRIMARY KEY,
                pet_id INTEGER NOT NULL,
                vaccine_name TEXT NOT NULL
                    CHECK (TRIM(vaccine_name) <> ''),
                date_administered TEXT NOT NULL,
                next_due_date TEXT,
                notes TEXT,
                FOREIGN KEY (pet_id)
                    REFERENCES Pets(pet_id)
            )
        """)
        conn.commit()


def add_vaccination(vaccination):
    """Add a new vaccination record."""

    vaccination.validate()

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            INSERT INTO Vaccinations (
                pet_id, vaccine_name,
                date_administered, next_due_date, notes
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            vaccination.pet_id,
            vaccination.vaccine_name,
            vaccination.date_administered,
            vaccination.next_due_date,
            vaccination.notes
        ))

        conn.commit()
        vaccination.vaccination_id = cursor.lastrowid

        return vaccination.vaccination_id


def get_vaccinations_by_pet(pet_id):
    """Retrieve vaccinations for a selected pet."""

    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT * FROM Vaccinations
            WHERE pet_id = ?
            ORDER BY date_administered DESC,
                     vaccination_id DESC
        """, (pet_id,)).fetchall()

        return [Vaccination(**dict(row)) for row in rows]


def get_vaccination_by_id(vaccination_id):
    """Retrieve one vaccination record."""

    with closing(get_connection()) as conn:
        row = conn.execute("""
            SELECT * FROM Vaccinations
            WHERE vaccination_id = ?
        """, (vaccination_id,)).fetchone()

        if row is None:
            return None

        return Vaccination(**dict(row))


def update_vaccination(vaccination):
    """Update an existing vaccination."""

    vaccination.validate()

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            UPDATE Vaccinations
            SET vaccine_name = ?,
                date_administered = ?,
                next_due_date = ?,
                notes = ?
            WHERE vaccination_id = ?
                AND pet_id = ?
        """, (
            vaccination.vaccine_name,
            vaccination.date_administered,
            vaccination.next_due_date,
            vaccination.notes,
            vaccination.vaccination_id,
            vaccination.pet_id
        ))

        conn.commit()

        return cursor.rowcount > 0


def delete_vaccination(vaccination_id):
    """Delete a vaccination record."""

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            DELETE FROM Vaccinations
            WHERE vaccination_id = ?
        """, (vaccination_id,))

        conn.commit()

        return cursor.rowcount > 0