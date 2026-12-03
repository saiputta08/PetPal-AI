import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from database import connection
from database.initialize import initialize_database
from services.pet_service import PetService
from services.feeding_service import FeedingService
from services.health_record_service import HealthRecordService
from services.ai_service import AIService


class UnifiedAITests(unittest.TestCase):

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
        self.feeding = FeedingService()
        self.health = HealthRecordService()
        self.ai = AIService()

        self.pet = self.create_pet("Luna")
        self.other_pet = self.create_pet("Buddy")

        self.feeding.register_feeding(
            pet_id=self.pet.pet_id,
            meal_name="Breakfast",
            feeding_time="08:00",
            food_type="Dry Food",
            portion_size=100,
            portion_unit="g",
            notes="PRIVATE_FEEDING_NOTE"
        )

        self.health.register_record(
            pet_id=self.pet.pet_id,
            category="Symptom",
            record_date="2026-12-01",
            title="Mild itching",
            notes="PRIVATE_HEALTH_NOTE"
        )

        self.feeding.register_feeding(
            pet_id=self.other_pet.pet_id,
            meal_name="Other Pet Meal",
            feeding_time="09:00",
            food_type="Wet Food",
            portion_size=50,
            portion_unit="g"
        )

        self.health.register_record(
            pet_id=self.other_pet.pet_id,
            category="Symptom",
            record_date="2026-12-01",
            title="OTHER_PET_HEALTH_RECORD"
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

    def test_all_context_categories(self):
        context = self.ai.get_pet_context(self.pet.pet_id)

        expected = {
            "vaccinations",
            "medications",
            "appointments",
            "reminders",
            "feeding_schedules",
            "health_records"
        }

        self.assertTrue(expected.issubset(context))

    def test_feeding_context(self):
        records = self.ai.get_feeding_context(self.pet.pet_id)

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["meal_name"], "Breakfast")

    def test_health_context(self):
        records = self.ai.get_health_context(self.pet.pet_id)

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["title"], "Mild itching")

    def test_personalized_prompt(self):
        prompt = self.ai.build_prompt(
            "Summarize my pet care information",
            self.pet.pet_id
        )

        self.assertIn("Breakfast", prompt)
        self.assertIn("Mild itching", prompt)

    def test_private_notes_excluded(self):
        prompt = self.ai.build_prompt(
            "Give me pet care recommendations",
            self.pet.pet_id
        )

        self.assertNotIn("PRIVATE_FEEDING_NOTE", prompt)
        self.assertNotIn("PRIVATE_HEALTH_NOTE", prompt)

    def test_pet_data_isolation(self):
        prompt = self.ai.build_prompt(
            "Summarize my pet care information",
            self.pet.pet_id
        )

        self.assertNotIn("Other Pet Meal", prompt)
        self.assertNotIn("OTHER_PET_HEALTH_RECORD", prompt)

    @patch("services.ai_service.requests.post")
    def test_local_feeding_summary(self, post):
        answer = self.ai.ask(
            "Feeding summary",
            self.pet.pet_id
        )

        self.assertIn("Breakfast", answer)
        self.assertIn("PRIVATE_FEEDING_NOTE", answer)
        post.assert_not_called()

    @patch("services.ai_service.requests.post")
    def test_local_health_summary(self, post):
        answer = self.ai.ask(
            "Health summary",
            self.pet.pet_id
        )

        self.assertIn("Mild itching", answer)
        self.assertIn("PRIVATE_HEALTH_NOTE", answer)
        post.assert_not_called()

    @patch("services.ai_service.requests.post")
    def test_local_vet_questions(self, post):
        answer = self.ai.ask(
            "Vet questions",
            self.pet.pet_id
        )

        self.assertIn("Mild itching", answer)
        post.assert_not_called()

    @patch("services.ai_service.requests.post")
    def test_no_pet_selected(self, post):
        for question in (
            "Feeding summary",
            "Health summary",
            "Vet questions"
        ):
            self.assertEqual(
                self.ai.ask(question),
                "Please select a pet first."
            )

        post.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
