from database.pet_repository import create_pets_table
from database.vaccination_repository import create_vaccinations_table
from database.medication_repository import create_medications_table
from database.appointment_repository import create_appointments_table
from database.reminder_repository import create_reminders_table


def initialize_database():
    """Initialize all PetPal database tables in foreign-key order."""
    create_pets_table()
    create_vaccinations_table()
    create_medications_table()
    create_appointments_table()
    create_reminders_table()
    print("Database initialized successfully.")


if __name__ == "__main__":
    initialize_database()
