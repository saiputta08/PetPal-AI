from database.pet_repository import create_pets_table


def initialize_database():
    """Initialize all PetPal database tables."""
    create_pets_table()
    print("Database initialized successfully.")


if __name__ == "__main__":
    initialize_database()