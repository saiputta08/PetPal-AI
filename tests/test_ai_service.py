from uuid import uuid4

from database.initialize import initialize_database
from services.pet_service import PetService
from services.ai_service import AIService


def run_tests():
    initialize_database()

    pet_service = PetService()
    ai_service = AIService()

    pet = pet_service.register_pet(
        name="AI Test Pet",
        species="Dog",
        breed="Golden Retriever",
        date_of_birth="2022-05-10",
        gender="Male",
        weight_kg=25,
        activity_level="High",
        microchip_number=uuid4().hex
    )

    try:
        # Test 1: Retrieve available pets
        pets = ai_service.get_available_pets()

        assert any(p.pet_id == pet.pet_id for p in pets)
        print("PASS: Retrieve registered pets")

        # Test 2: Retrieve personalized context
        context = ai_service.get_pet_context(pet.pet_id)

        assert context["name"] == "AI Test Pet"
        assert context["species"] == "Dog"
        assert context["weight_kg"] == 25
        print("PASS: Retrieve personalized pet context")

        # Test 3: Generate personalized prompt
        prompt = ai_service.build_prompt(
            "How often should my pet exercise?",
            pet.pet_id
        )

        assert "Golden Retriever" in prompt
        assert "How often should my pet exercise?" in prompt
        print("PASS: Personalized prompt generation")

        # Test 4: General question
        prompt = ai_service.build_prompt(
            "How do I care for a dog?"
        )

        assert "No pet selected." in prompt
        print("PASS: General question handling")

        # Test 5: Reject empty questions
        try:
            ai_service.build_prompt("   ")
        except ValueError:
            print("PASS: Empty question rejected")
        else:
            raise AssertionError("Empty question accepted")

        # Test 6: Privacy protection
        assert "microchip_number" not in context
        assert "photo_path" not in context
        assert "notes" not in context
        print("PASS: Sensitive profile fields excluded")

        # Test 7: Temporary AI response
        response = ai_service.ask(
            "How should I care for my pet?",
            pet.pet_id
        )

        assert "AI model is not connected yet" in response
        print("PASS: Preview mode response")

        # Test 8: Veterinary safety instructions
        prompt = ai_service.build_prompt("My pet is sick")

        assert "Do not diagnose" in prompt
        assert "veterinary care" in prompt
        print("PASS: Veterinary safety instructions")

    finally:
        pet_service.remove_pet(pet.pet_id)

    print("All AI service tests passed successfully.")
    print("Test pet removed successfully.")


if __name__ == "__main__":
    run_tests()
