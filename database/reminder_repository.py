from contextlib import closing

from database.connection import get_connection
from models.reminder import Reminder


def create_reminders_table():
    with closing(get_connection()) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS Reminders (
                reminder_id INTEGER PRIMARY KEY,
                appointment_id INTEGER NOT NULL UNIQUE,
                reminder_datetime TEXT NOT NULL,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (appointment_id)
                    REFERENCES Appointments(appointment_id) ON DELETE CASCADE
            )
        """)
        conn.commit()


def add_reminder(reminder):
    reminder.validate()
    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            INSERT INTO Reminders (appointment_id, reminder_datetime, notes)
            VALUES (?, ?, ?)
        """, (reminder.appointment_id, reminder.reminder_datetime, reminder.notes))
        conn.commit()
        reminder.reminder_id = cursor.lastrowid
        return cursor.lastrowid


def get_reminders():
    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT r.reminder_id, r.appointment_id, r.reminder_datetime, r.notes,
                   p.name AS pet_name, a.appointment_date, a.appointment_time,
                   a.clinic_name, a.reason
            FROM Reminders r
            JOIN Appointments a ON a.appointment_id = r.appointment_id
            JOIN Pets p ON p.pet_id = a.pet_id
            ORDER BY r.reminder_datetime
        """).fetchall()
        return [Reminder(**dict(row)) for row in rows]


def get_reminder_by_id(reminder_id):
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT reminder_id, appointment_id, reminder_datetime, notes FROM Reminders WHERE reminder_id = ?", (reminder_id,)
        ).fetchone()
        return Reminder(**dict(row)) if row else None


def update_reminder(reminder):
    reminder.validate()
    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            UPDATE Reminders
            SET reminder_datetime = ?, notes = ?
            WHERE reminder_id = ? AND appointment_id = ?
        """, (reminder.reminder_datetime, reminder.notes,
              reminder.reminder_id, reminder.appointment_id))
        conn.commit()
        return cursor.rowcount > 0


def delete_reminder(reminder_id):
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "DELETE FROM Reminders WHERE reminder_id = ?", (reminder_id,)
        )
        conn.commit()
        return cursor.rowcount > 0
