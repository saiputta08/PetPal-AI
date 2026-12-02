from models.medication import Medication
from database.pet_repository import get_all_pets
from database.medication_repository import (
    add_medication,
    get_medications_by_pet,
    get_medication_by_id,
    update_medication,
    delete_medication
)


def test_crud():

    # Find an existing pet
    pets = get_all_pets()

    if not pets:
        raise AssertionError("Please register a pet first.")

    pet = pets[0]

    print("Testing pet:", pet.name)
    print("----------------------------")

    # CREATE
    medication = Medication(
        pet_id=pet.pet_id,
        medication_name="Test Medication",
        dosage="1 tablet",
        frequency="Once daily",
        start_date="2026-12-01",
        end_date="2026-12-31",
        notes="Test medication record"
    )

    medication_id = add_medication(medication)

    print("CREATE: Medication added.")
    print("Medication ID:", medication_id)

    try:
        # READ
        records = get_medications_by_pet(pet.pet_id)

        assert any(
            record.medication_id == medication_id
            for record in records
        )

        print("READ: Medication found.")

        # UPDATE
        medication.notes = "Updated medication notes"

        assert update_medication(medication)

        updated = get_medication_by_id(medication_id)

        assert updated.notes == "Updated medication notes"

        print("UPDATE: Medication updated.")
        print("New notes:", updated.notes)

    finally:
        # DELETE
        assert delete_medication(medication_id)

    assert get_medication_by_id(medication_id) is None

    print("DELETE: Medication deleted.")
    print("----------------------------")
    print("ALL MEDICATION CRUD TESTS PASSED!")


if __name__ == "__main__":
    test_crud()