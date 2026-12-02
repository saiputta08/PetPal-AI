from database.pet_repository import create_pets_table
from database.vaccination_repository import create_vaccinations_table
from database.medication_repository import create_medications_table


def initialize_database():
    """Initialize all PetPal database tables."""

    create_pets_table()
    create_vaccinations_table()
    create_medications_table()

    print("Database initialized successfully.")


if __name__ == "__main__":
    initialize_database()