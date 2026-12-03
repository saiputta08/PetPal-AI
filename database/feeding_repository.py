from contextlib import closing

from database.connection import get_connection
from models.feeding import FeedingSchedule


def create_feeding_schedules_table():
    """Create the FeedingSchedules table if it does not exist."""

    with closing(get_connection()) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS FeedingSchedules (
                feeding_id INTEGER PRIMARY KEY,
                pet_id INTEGER NOT NULL,
                meal_name TEXT NOT NULL
                    CHECK (TRIM(meal_name) <> ''),
                feeding_time TEXT NOT NULL
                    CHECK (TRIM(feeding_time) <> ''),
                food_type TEXT NOT NULL
                    CHECK (TRIM(food_type) <> ''),
                portion_size REAL NOT NULL
                    CHECK (portion_size > 0),
                portion_unit TEXT NOT NULL
                    CHECK (TRIM(portion_unit) <> ''),
                notes TEXT,
                FOREIGN KEY (pet_id)
                    REFERENCES Pets(pet_id)
            )
        """)
        conn.commit()


def add_feeding_schedule(schedule):
    """Add a new feeding schedule entry."""

    schedule.validate()

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            INSERT INTO FeedingSchedules (
                pet_id, meal_name, feeding_time,
                food_type, portion_size, portion_unit, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            schedule.pet_id,
            schedule.meal_name,
            schedule.feeding_time,
            schedule.food_type,
            schedule.portion_size,
            schedule.portion_unit,
            schedule.notes
        ))

        conn.commit()
        schedule.feeding_id = cursor.lastrowid

        return schedule.feeding_id


def get_feeding_schedules_by_pet(pet_id):
    """Retrieve feeding schedules for a pet in chronological time order."""

    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT * FROM FeedingSchedules
            WHERE pet_id = ?
            ORDER BY feeding_time ASC, feeding_id ASC
        """, (pet_id,)).fetchall()

        return [FeedingSchedule(**dict(row)) for row in rows]


def get_feeding_schedule_by_id(feeding_id):
    """Retrieve one feeding schedule entry by ID."""

    with closing(get_connection()) as conn:
        row = conn.execute("""
            SELECT * FROM FeedingSchedules
            WHERE feeding_id = ?
        """, (feeding_id,)).fetchone()

        if row is None:
            return None

        return FeedingSchedule(**dict(row))


def update_feeding_schedule(schedule):
    """Update an existing feeding schedule entry."""

    schedule.validate()

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            UPDATE FeedingSchedules
            SET meal_name = ?,
                feeding_time = ?,
                food_type = ?,
                portion_size = ?,
                portion_unit = ?,
                notes = ?
            WHERE feeding_id = ?
                AND pet_id = ?
        """, (
            schedule.meal_name,
            schedule.feeding_time,
            schedule.food_type,
            schedule.portion_size,
            schedule.portion_unit,
            schedule.notes,
            schedule.feeding_id,
            schedule.pet_id
        ))

        conn.commit()

        return cursor.rowcount > 0


def delete_feeding_schedule(feeding_id):
    """Delete a feeding schedule entry."""

    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            DELETE FROM FeedingSchedules
            WHERE feeding_id = ?
        """, (feeding_id,))

        conn.commit()

        return cursor.rowcount > 0
