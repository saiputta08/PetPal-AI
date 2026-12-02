import sqlite3
from database.connection import get_connection
from database.initialize import initialize_database


def test_database():
    initialize_database()
    conn = get_connection()

    sql = """
        INSERT INTO Pets
        (name, species, breed, date_of_birth,
         gender, weight_kg, microchip_number)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """

    try:
        conn.execute("BEGIN")

        valid_pet = (
            "Max", "Dog", "Golden Retriever",
            "2022-05-10", "Male", 25, "TEST123456"
        )

        conn.execute(sql, valid_pet)
        print("PASS: Valid pet registration")

        invalid_pets = [
            ("Missing name",
             (None, "Dog", "Labrador",
              "2022-01-01", "Male", 20, None)),

            ("Negative weight",
             ("Buddy", "Dog", "Labrador",
              "2022-01-01", "Male", -5, None)),

            ("Invalid gender",
             ("Buddy", "Dog", "Labrador",
              "2022-01-01", "Invalid", 20, None)),

            ("Duplicate microchip",
             ("Buddy", "Dog", "Labrador",
              "2022-01-01", "Male", 20, "TEST123456")),

            ("Missing breed",
             ("Buddy", "Dog", None,
              "2022-01-01", "Male", 20, None))
        ]

        for test_name, pet in invalid_pets:
            try:
                conn.execute(sql, pet)
            except sqlite3.IntegrityError:
                print(f"PASS: {test_name} rejected")
            else:
                raise AssertionError(f"FAIL: {test_name}")

    finally:
        conn.rollback()
        conn.close()

    print("Testing completed. Test data removed.")


if __name__ == "__main__":
    test_database()