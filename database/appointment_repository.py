from contextlib import closing

from database.connection import get_connection
from models.appointment import Appointment


def create_appointments_table():
    with closing(get_connection()) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS Appointments (
                appointment_id INTEGER PRIMARY KEY,
                pet_id INTEGER NOT NULL,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                clinic_name TEXT NOT NULL CHECK (TRIM(clinic_name) <> ''),
                reason TEXT NOT NULL CHECK (TRIM(reason) <> ''),
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (pet_id) REFERENCES Pets(pet_id)
            )
        """)
        conn.commit()


def add_appointment(appointment):
    appointment.validate()
    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            INSERT INTO Appointments
            (pet_id, appointment_date, appointment_time, clinic_name, reason, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (appointment.pet_id, appointment.appointment_date,
              appointment.appointment_time, appointment.clinic_name,
              appointment.reason, appointment.notes))
        conn.commit()
        appointment.appointment_id = cursor.lastrowid
        return cursor.lastrowid


def get_appointments_by_pet(pet_id):
    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT appointment_id, pet_id, appointment_date, appointment_time,
                   clinic_name, reason, notes FROM Appointments
            WHERE pet_id = ?
            ORDER BY appointment_date, appointment_time, appointment_id
        """, (pet_id,)).fetchall()
        return [Appointment(**dict(row)) for row in rows]


def get_all_appointments():
    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT a.*, p.name AS pet_name
            FROM Appointments a JOIN Pets p ON p.pet_id = a.pet_id
            ORDER BY a.appointment_date, a.appointment_time
        """).fetchall()
        return rows


def get_appointment_by_id(appointment_id):
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT appointment_id, pet_id, appointment_date, appointment_time, clinic_name, reason, notes FROM Appointments WHERE appointment_id = ?",
            (appointment_id,)
        ).fetchone()
        return Appointment(**dict(row)) if row else None


def update_appointment(appointment):
    appointment.validate()
    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            UPDATE Appointments
            SET appointment_date = ?, appointment_time = ?,
                clinic_name = ?, reason = ?, notes = ?
            WHERE appointment_id = ? AND pet_id = ?
        """, (appointment.appointment_date, appointment.appointment_time,
              appointment.clinic_name, appointment.reason, appointment.notes,
              appointment.appointment_id, appointment.pet_id))
        conn.commit()
        return cursor.rowcount > 0


def delete_appointment(appointment_id):
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "DELETE FROM Appointments WHERE appointment_id = ?",
            (appointment_id,)
        )
        conn.commit()
        return cursor.rowcount > 0
