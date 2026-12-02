import sqlite3
from uuid import uuid4

from database.connection import get_connection
from database.initialize import initialize_database
from models.feeding import format_feeding_time, parse_feeding_time, parse_portion_size
from services.ai_service import AIService
from services.feeding_service import FeedingService
from services.pet_service import PetService


def test_feeding_management():
    initialize_database()

    pet_service = PetService()
    feeding_service = FeedingService()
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
    bella = pet_service.register_pet(
        name="Bella",
        species="Cat",
        breed="Siamese",
        date_of_birth="2021-09-03",
        gender="Female",
        weight_kg=4.2,
        microchip_number=uuid4().hex,
    )

    try:
        # 1. Time and portion parsing helpers
        assert parse_feeding_time("8 a.m.") == "08:00"
        assert parse_feeding_time("6:00 PM") == "18:00"
        assert format_feeding_time("19:00") == "7:00 PM"
        assert parse_portion_size("½") == 0.5
        assert parse_portion_size("1/2") == 0.5
        print("PASS: Time and portion parsing helpers")

        # 2. Add meals out of order and verify chronological sorting
        dinner = feeding_service.register_feeding(
            pet_id=milo.pet_id,
            meal_name="Dinner",
            feeding_time="6 p.m.",
            food_type="dry food",
            portion_size="½",
            portion_unit="cup",
        )
        breakfast = feeding_service.register_feeding(
            pet_id=milo.pet_id,
            meal_name="Breakfast",
            feeding_time="8 a.m.",
            food_type="dry food",
            portion_size="1/2",
            portion_unit="cup",
        )
        bella_meal = feeding_service.register_feeding(
            pet_id=bella.pet_id,
            meal_name="Morning Wet Meal",
            feeding_time="07:30",
            food_type="wet food",
            portion_size=1,
            portion_unit="can",
        )

        milo_meals = feeding_service.list_feedings(milo.pet_id)
        assert [m.meal_name for m in milo_meals] == ["Breakfast", "Dinner"]
        assert milo_meals[0].feeding_time == "08:00"
        assert milo_meals[1].feeding_time == "18:00"
        print("PASS: Meals sorted chronologically by feeding time")

        # 3. Pet profile isolation
        bella_meals = feeding_service.list_feedings(bella.pet_id)
        assert len(bella_meals) == 1
        assert bella_meals[0].meal_name == "Morning Wet Meal"
        print("PASS: Feeding schedules isolated per pet")

        # 4. Edit dinner time and verify persistence across fresh service instance
        feeding_service.edit_feeding(
            dinner.feeding_id,
            feeding_time="7 p.m.",
        )
        reopened_service = FeedingService()
        persisted = reopened_service.find_feeding(dinner.feeding_id)
        assert persisted.feeding_time == "19:00"
        assert persisted.formatted_time() == "7:00 PM"
        print("PASS: Updated meal persists across service instances")

        # 5. AI summary on saved routine
        summary = ai_service.feeding_summary(milo.pet_id)
        assert (
            "Milo has two scheduled meals per day, totaling 1 cup of dry food."
            in summary
        )
        assert "Breakfast at 8:00 AM" in summary
        assert "Dinner at 7:00 PM" in summary

        ask_summary = ai_service.ask("Feeding summary", milo.pet_id)
        assert "totaling 1 cup of dry food" in ask_summary

        context = ai_service.get_pet_context(milo.pet_id)
        assert len(context["feeding_schedules"]) == 2
        print("PASS: AI feeding summary and context generation")

        # 6. Validation errors and DB constraints
        invalid_inputs = [
            {"meal_name": "   ", "feeding_time": "08:00", "food_type": "dry food", "portion_size": 1, "portion_unit": "cup"},
            {"meal_name": "Snack", "feeding_time": "invalid-time", "food_type": "treats", "portion_size": 1, "portion_unit": "piece"},
            {"meal_name": "Snack", "feeding_time": "14:00", "food_type": "", "portion_size": 1, "portion_unit": "piece"},
            {"meal_name": "Snack", "feeding_time": "14:00", "food_type": "treats", "portion_size": -1, "portion_unit": "piece"},
            {"meal_name": "Snack", "feeding_time": "14:00", "food_type": "treats", "portion_size": 1, "portion_unit": ""},
        ]
        for payload in invalid_inputs:
            try:
                feeding_service.register_feeding(pet_id=milo.pet_id, **payload)
            except ValueError:
                pass
            else:
                raise AssertionError(f"Expected ValueError for {payload}")
        print("PASS: Invalid feeding inputs rejected")

        # Direct SQLite constraint check
        conn = get_connection()
        try:
            try:
                conn.execute(
                    """
                    INSERT INTO FeedingSchedules
                    (pet_id, meal_name, feeding_time, food_type, portion_size, portion_unit)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (milo.pet_id, "Bad", "08:00", "dry", 0, "cup"),
                )
            except sqlite3.IntegrityError:
                print("PASS: FeedingSchedules DB CHECK constraint enforced")
            else:
                raise AssertionError("Zero portion_size should fail DB constraint")
        finally:
            conn.close()

        # 7. Delete meal and confirm AI summary updates with remaining records
        assert feeding_service.remove_feeding(breakfast.feeding_id)
        updated_summary = ai_service.feeding_summary(milo.pet_id)
        assert (
            "Milo has one scheduled meal per day, totaling 0.5 cup of dry food."
            in updated_summary
        )
        assert "Breakfast" not in updated_summary
        assert "Dinner at 7:00 PM" in updated_summary
        print("PASS: Deleted meal excluded from updated AI summary")

        # Clean up remaining test records before removing pets
        feeding_service.remove_feeding(dinner.feeding_id)
        feeding_service.remove_feeding(bella_meal.feeding_id)

        assert feeding_service.list_feedings(milo.pet_id) == []
        empty_summary = ai_service.feeding_summary(milo.pet_id)
        assert "no scheduled meals yet" in empty_summary
        print("PASS: Empty feeding schedule handled cleanly")

    finally:
        for pet in (milo, bella):
            for entry in feeding_service.list_feedings(pet.pet_id):
                feeding_service.remove_feeding(entry.feeding_id)
            pet_service.remove_pet(pet.pet_id)

    print("All feeding management tests passed successfully.")


if __name__ == "__main__":
    test_feeding_management()
