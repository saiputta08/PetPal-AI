from models.vaccination import Vaccination
from database.pet_repository import get_all_pets
from database.vaccination_repository import (
    add_vaccination,
    get_vaccinations_by_pet,
    get_vaccination_by_id,
    update_vaccination,
    delete_vaccination
)


def test_crud():

    # Find an existing pet
    pets = get_all_pets()

    if not pets:
        print("Please register a pet first.")
        return

    pet = pets[0]

    print("Testing pet:", pet.name)
    print("----------------------------")

    # CREATE
    vaccination = Vaccination(
        pet_id=pet.pet_id,
        vaccine_name="Rabies",
        date_administered="2026-12-01",
        next_due_date="2027-12-01",
        notes="Test vaccination"
    )

    vaccination_id = add_vaccination(vaccination)

    print("CREATE: Vaccination added.")
    print("Vaccination ID:", vaccination_id)

    # READ
    records = get_vaccinations_by_pet(pet.pet_id)

    assert any(
        record.vaccination_id == vaccination_id
        for record in records
    )

    print("READ: Vaccination found.")

    # UPDATE
    vaccination.notes = "Updated test notes"

    assert update_vaccination(vaccination)

    updated = get_vaccination_by_id(vaccination_id)

    assert updated.notes == "Updated test notes"

    print("UPDATE: Vaccination updated.")
    print("New notes:", updated.notes)

    # DELETE
    assert delete_vaccination(vaccination_id)

    assert get_vaccination_by_id(vaccination_id) is None

    print("DELETE: Vaccination deleted.")

    print("----------------------------")
    print("ALL CRUD TESTS PASSED!")


if __name__ == "__main__":
    test_crud()