from models.pet import Pet
from database.initialize import initialize_database
from database.pet_repository import (
    add_pet,
    get_all_pets,
    get_pet_by_id,
    update_pet,
    delete_pet
)


def test_pet_crud():
    initialize_database()

    pet = Pet(
        "Test Max",
        "Dog",
        "Golden Retriever",
        "2022-05-10",
        "Male",
        25
    )

    pet_id = add_pet(pet)

    try:
        assert pet_id is not None
        print("PASS: Create pet")

        saved_pet = get_pet_by_id(pet_id)
        assert saved_pet.name == "Test Max"
        print("PASS: Read individual pet")

        pets = get_all_pets()
        assert any(p.pet_id == pet_id for p in pets)
        print("PASS: Read all pets")

        saved_pet.weight_kg = 27
        assert update_pet(saved_pet)
        assert get_pet_by_id(pet_id).weight_kg == 27
        print("PASS: Update pet")

        assert delete_pet(pet_id)
        assert get_pet_by_id(pet_id) is None
        print("PASS: Delete pet")

    finally:
        if get_pet_by_id(pet_id) is not None:
            delete_pet(pet_id)

    print("All CRUD tests passed successfully.")


if __name__ == "__main__":
    test_pet_crud()
