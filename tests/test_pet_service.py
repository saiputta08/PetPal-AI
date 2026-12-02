from uuid import uuid4
from services.pet_service import PetService
from database.initialize import initialize_database


def test_pet_service():
    initialize_database()
    service = PetService()
    created_ids = []

    data = {
        "name": "  Test Max  ",
        "species": "Dog",
        "breed": "Labrador",
        "date_of_birth": "2022-05-10",
        "gender": "Male",
        "weight_kg": "25",
        "microchip_number": uuid4().hex
    }

    try:
        pet = service.register_pet(**data)
        created_ids.append(pet.pet_id)

        assert pet.name == "Test Max"
        assert pet.weight_kg == 25.0
        print("PASS: Registration and input cleaning")

        assert service.find_pet(pet.pet_id).name == "Test Max"
        print("PASS: Find pet")

        assert any(
            p.pet_id == pet.pet_id
            for p in service.list_pets()
        )
        print("PASS: List pets")

        updated = service.edit_pet(pet.pet_id, weight_kg="28")
        assert updated.weight_kg == 28.0
        assert service.find_pet(pet.pet_id).weight_kg == 28.0
        print("PASS: Edit pet")

        invalid_cases = [
            ("Empty name", {"name": ""}),
            ("Invalid weight", {"weight_kg": "abc"}),
            ("Negative weight", {"weight_kg": -5}),
            ("Future DOB", {"date_of_birth": "2999-01-01"}),
            ("Invalid gender", {"gender": "Invalid"}),
            ("Invalid activity level", {"activity_level": "Invalid"}),
            ("Duplicate microchip", {})
        ]

        for label, changes in invalid_cases:
            invalid_data = dict(data)
            if label != "Duplicate microchip":
                invalid_data["microchip_number"] = None
            invalid_data.update(changes)

            try:
                unexpected = service.register_pet(**invalid_data)
            except ValueError:
                print(f"PASS: {label} rejected")
            else:
                created_ids.append(unexpected.pet_id)
                raise AssertionError(f"FAIL: {label}")

        assert service.remove_pet(pet.pet_id)
        created_ids.remove(pet.pet_id)
        print("PASS: Remove pet")

        try:
            service.find_pet(pet.pet_id)
        except ValueError:
            print("PASS: Missing pet handled")
        else:
            raise AssertionError("FAIL: Missing pet")

    finally:
        for pet_id in created_ids:
            service.remove_pet(pet_id)

    print("All service tests passed successfully.")


if __name__ == "__main__":
    test_pet_service()
