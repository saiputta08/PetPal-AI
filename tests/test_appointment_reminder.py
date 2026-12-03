import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database import connection
from database.initialize import initialize_database
from database.pet_repository import add_pet
from models.pet import Pet
from services.appointment_service import AppointmentService
from services.reminder_service import ReminderService


class AppointmentReminderTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_petpal.db"
        self.path_patcher = patch.object(connection, "DB_PATH", self.db_path)
        self.path_patcher.start()
        initialize_database()
        pet = Pet(name="Milo", species="Dog", breed="Mixed",
                  date_of_birth="2022-01-01", gender="Male", weight_kg=12)
        add_pet(pet)
        self.pet_id = pet.pet_id
        self.appointments = AppointmentService()
        self.reminders = ReminderService()

    def tearDown(self):
        self.path_patcher.stop()
        self.temp_dir.cleanup()

    def test_appointment_create_list_edit_delete(self):
        item = self.appointments.add(
            pet_id=self.pet_id, appointment_date="2027-01-15",
            appointment_time="10:30", clinic_name="Happy Paws",
            reason="Annual checkup", notes=""
        )
        self.assertEqual(len(self.appointments.list_for_pet(self.pet_id)), 1)
        updated = self.appointments.edit(item.appointment_id, reason="Vaccination")
        self.assertEqual(updated.reason, "Vaccination")
        self.assertTrue(self.appointments.remove(item.appointment_id))
        self.assertEqual(self.appointments.list_for_pet(self.pet_id), [])

    def test_invalid_appointment_date_is_rejected(self):
        with self.assertRaises(ValueError):
            self.appointments.add(
                pet_id=self.pet_id, appointment_date="not-a-date",
                appointment_time="10:30", clinic_name="Happy Paws",
                reason="Checkup"
            )

    def test_reminder_create_edit_delete_and_cascade(self):
        appointment = self.appointments.add(
            pet_id=self.pet_id, appointment_date="2027-02-10",
            appointment_time="09:00", clinic_name="Happy Paws",
            reason="Checkup"
        )
        reminder = self.reminders.add(
            appointment_id=appointment.appointment_id,
            reminder_datetime="2027-02-09 09:00", notes="One day before"
        )
        self.assertEqual(len(self.reminders.list_all()), 1)
        self.reminders.edit(reminder.reminder_id,
                            reminder_datetime="2027-02-09 08:00")
        self.assertEqual(self.reminders.list_all()[0].reminder_datetime,
                         "2027-02-09 08:00")
        self.appointments.remove(appointment.appointment_id)
        self.assertEqual(self.reminders.list_all(), [])

    def test_invalid_reminder_datetime_is_rejected(self):
        with self.assertRaises(ValueError):
            self.reminders.add(appointment_id=1,
                               reminder_datetime="tomorrow morning")


if __name__ == "__main__":
    unittest.main()
