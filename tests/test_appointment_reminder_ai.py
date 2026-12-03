import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database import connection
from database.initialize import initialize_database
from services.pet_service import PetService
from services.appointment_service import AppointmentService
from services.reminder_service import ReminderService
from services.ai_service import AIService


class AppointmentReminderAITests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        patcher = patch.object(
            connection,
            "DB_PATH",
            Path(self.temp_dir.name) / "test_petpal.db"
        )

        patcher.start()
        self.addCleanup(patcher.stop)

        initialize_database()

        self.pets = PetService()
        self.appointments = AppointmentService()
        self.reminders = ReminderService()
        self.ai = AIService()

        self.pet = self.create_pet("Luna")
        self.other_pet = self.create_pet("Buddy")

        self.appointment = self.appointments.add(
            pet_id=self.pet.pet_id,
            appointment_date="2027-01-15",
            appointment_time="10:30",
            clinic_name="Happy Paws",
            reason="Routine checkup",
            notes="PRIVATE_APPOINTMENT_NOTE"
        )

        self.reminder = self.reminders.add(
            appointment_id=self.appointment.appointment_id,
            reminder_datetime="2027-01-14 10:30",
            notes="PRIVATE_REMINDER_NOTE"
        )

        other_appointment = self.appointments.add(
            pet_id=self.other_pet.pet_id,
            appointment_date="2027-02-20",
            appointment_time="09:00",
            clinic_name="Other Pet Clinic",
            reason="Other pet checkup"
        )

        self.reminders.add(
            appointment_id=other_appointment.appointment_id,
            reminder_datetime="2027-02-19 09:00"
        )

    def create_pet(self, name):
        return self.pets.register_pet(
            name=name,
            species="Dog",
            breed="Poodle",
            date_of_birth="2023-01-01",
            gender="Female",
            weight_kg=8
        )

    def test_appointment_context(self):
        records = self.ai.get_appointment_context(
            self.pet.pet_id
        )

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["clinic_name"], "Happy Paws")

    def test_reminder_context(self):
        records = self.ai.get_reminder_context(
            self.pet.pet_id
        )

        self.assertEqual(len(records), 1)
        self.assertEqual(
            records[0]["reminder_datetime"],
            "2027-01-14 10:30"
        )

    def test_personalized_context(self):
        context = self.ai.get_pet_context(self.pet.pet_id)

        self.assertIn("appointments", context)
        self.assertIn("reminders", context)
        self.assertIn("vaccinations", context)
        self.assertIn("medications", context)

    def test_personalized_prompt(self):
        prompt = self.ai.build_prompt(
            "When is my next appointment?",
            self.pet.pet_id
        )

        self.assertIn("Happy Paws", prompt)
        self.assertIn("2027-01-15", prompt)
        self.assertIn("2027-01-14 10:30", prompt)

    def test_pet_data_isolation(self):
        prompt = self.ai.build_prompt(
            "Show my care information",
            self.pet.pet_id
        )

        self.assertNotIn("Other Pet Clinic", prompt)
        self.assertNotIn("2027-02-19", prompt)

    def test_private_notes_excluded(self):
        prompt = self.ai.build_prompt(
            "Summarize my records",
            self.pet.pet_id
        )

        self.assertNotIn("PRIVATE_APPOINTMENT_NOTE", prompt)
        self.assertNotIn("PRIVATE_REMINDER_NOTE", prompt)

    @patch("services.ai_service.requests.post")
    def test_local_appointment_summary(self, post):
        response = self.ai.ask(
            "Show my appointments",
            self.pet.pet_id
        )

        self.assertIn("Happy Paws", response)
        self.assertIn("2027-01-15", response)
        post.assert_not_called()

    @patch("services.ai_service.requests.post")
    def test_local_reminder_summary(self, post):
        response = self.ai.ask(
            "Show my reminders",
            self.pet.pet_id
        )

        self.assertIn("2027-01-14 10:30", response)
        post.assert_not_called()

    @patch("services.ai_service.requests.post")
    def test_no_pet_selected(self, post):
        self.assertEqual(
            self.ai.ask("Show appointments"),
            "Please select a pet first."
        )

        self.assertEqual(
            self.ai.ask("Show reminders"),
            "Please select a pet first."
        )

        post.assert_not_called()

    def test_empty_records(self):
        pet = self.create_pet("Empty Records Pet")

        self.assertEqual(
            self.ai.get_appointment_context(pet.pet_id), []
        )

        self.assertEqual(
            self.ai.get_reminder_context(pet.pet_id), []
        )

    def test_deleted_appointment_removes_ai_context(self):
        self.appointments.remove(
            self.appointment.appointment_id
        )

        self.assertEqual(
            self.ai.get_appointment_context(self.pet.pet_id), []
        )

        self.assertEqual(
            self.ai.get_reminder_context(self.pet.pet_id), []
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
