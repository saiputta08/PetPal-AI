import sqlite3
from uuid import uuid4

from database.connection import get_connection
from database.initialize import initialize_database
from services.ai_service import AIService
from services.health_record_service import HealthRecordService
from services.pet_service import PetService


def test_health_records():
    initialize_database()

    pet_service = PetService()
    health_service = HealthRecordService()
    ai_service = AIService()

    milo = pet_service.register_pet(
        name="Milo",
        species="Dog",
        breed="Beagle",
        date_of_birth="2022-04-12",
        gender="Male",
        weight_kg=12.5,
        microchip_number=uuid4().hex,
    )
    luna = pet_service.register_pet(
        name="Luna",
        species="Cat",
        breed="Tabby",
        date_of_birth="2020-08-21",
        gender="Female",
        weight_kg=4.8,
        microchip_number=uuid4().hex,
    )

    try:
        # 1. Create records and verify most-recent-first ordering
        older_vaccine = health_service.register_record(
            pet_id=milo.pet_id,
            category="Vaccination",
            record_date="2026-05-10",
            title="Rabies Booster",
            notes="Administered without reaction.",
        )
        annual_visit = health_service.register_record(
            pet_id=milo.pet_id,
            category="vet visit",
            record_date="2026-11-15",
            title="Annual checkup",
            notes="Vet asked to monitor water intake and recheck weight in 3 months.",
        )
        luna_record = health_service.register_record(
            pet_id=luna.pet_id,
            category="Medication",
            record_date="2026-11-20",
            title="Flea Prevention",
            notes="Monthly topical dose applied.",
        )

        milo_records = health_service.list_records(milo.pet_id)
        assert [r.title for r in milo_records] == [
            "Annual checkup",
            "Rabies Booster",
        ]
        assert milo_records[0].category == "Vet Visit"
        print("PASS: Health records ordered most recent first")

        # 2. Pet isolation
        luna_records = health_service.list_records(luna.pet_id)
        assert len(luna_records) == 1
        assert luna_records[0].title == "Flea Prevention"
        print("PASS: Health records isolated per pet")

        # 3. Edit record and verify persistence across fresh service instance
        health_service.edit_record(
            annual_visit.record_id,
            notes="Vet asked to monitor water intake, appetite, and recheck weight in 3 months.",
        )
        reopened_service = HealthRecordService()
        persisted = reopened_service.find_record(annual_visit.record_id)
        assert "appetite" in persisted.notes
        print("PASS: Edited health record persists across service instances")

        # 4. AI health summary and vet visit questions
        summary = ai_service.health_summary(milo.pet_id)
        assert "Health summary for Milo" in summary
        assert "2026-11-15 | Vet Visit: Annual checkup" in summary
        assert "monitor water intake, appetite" in summary

        questions = ai_service.vet_questions(milo.pet_id)
        assert "Suggested questions for Milo's next vet visit" in questions
        assert "Annual checkup" in questions
        assert "monitor water intake" in questions

        ask_summary = ai_service.ask("Health summary", milo.pet_id)
        assert "Annual checkup" in ask_summary

        ask_questions = ai_service.ask("Questions for the vet", milo.pet_id)
        assert "Suggested questions" in ask_questions

        context = ai_service.get_pet_context(milo.pet_id)
        assert len(context["health_records"]) == 2
        print("PASS: AI health summary and vet questions generated from notes")

        # 5. Validation errors and DB constraints
        invalid_payloads = [
            {"category": "InvalidCategory", "record_date": "2026-11-15", "title": "Test"},
            {"category": "Vet Visit", "record_date": "15-11-2026", "title": "Test"},
            {"category": "Vet Visit", "record_date": "2026-11-15", "title": "   "},
        ]
        for payload in invalid_payloads:
            try:
                health_service.register_record(pet_id=milo.pet_id, **payload)
            except ValueError:
                pass
            else:
                raise AssertionError(f"Expected ValueError for {payload}")
        print("PASS: Invalid health record inputs rejected")

        conn = get_connection()
        try:
            try:
                conn.execute(
                    """
                    INSERT INTO HealthRecords
                    (pet_id, category, record_date, title, notes)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (milo.pet_id, "BadCategory", "2026-11-15", "Test", None),
                )
            except sqlite3.IntegrityError:
                print("PASS: HealthRecords DB CHECK constraint enforced")
            else:
                raise AssertionError("Invalid category should fail DB constraint")
        finally:
            conn.close()

        # 6. Delete a record and verify AI reflects only remaining records
        assert health_service.remove_record(older_vaccine.record_id)
        remaining_summary = ai_service.health_summary(milo.pet_id)
        assert "1 saved record" in remaining_summary
        assert "Rabies Booster" not in remaining_summary
        assert "Annual checkup" in remaining_summary
        print("PASS: Deleted record excluded from updated AI summary")

        # Clean up remaining test records
        health_service.remove_record(annual_visit.record_id)
        health_service.remove_record(luna_record.record_id)

        assert health_service.list_records(milo.pet_id) == []
        assert "no saved health records yet" in ai_service.health_summary(milo.pet_id)
        print("PASS: Empty health history handled cleanly")

    finally:
        for pet in (milo, luna):
            for rec in health_service.list_records(pet.pet_id):
                health_service.remove_record(rec.record_id)
            pet_service.remove_pet(pet.pet_id)

    print("All health records tests passed successfully.")


if __name__ == "__main__":
    test_health_records()
