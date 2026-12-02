# PetPal AI — Vaccination and Medication Management

**Developer:** Emmaculata Sanga  
**Project:** PetPal AI  
**Branch:** feature/vaccination-medication  
**Course:** Object-Oriented Programming

## 1. Project Overview

The Vaccination and Medication Management module allows pet owners to store, manage, update, and retrieve vaccination and medication records for their registered pets.

The module integrates with the existing PetPal AI application using Python, Kivy, and SQLite.

## 2. Vaccination Management

- Add vaccination records.
- View vaccination history.
- Edit existing vaccination records.
- Delete vaccination records.
- Track vaccination administration dates.
- Track upcoming vaccination due dates.
- Automatically calculate vaccination status.
- Validate required fields and dates.
- Maintain separate records for each pet.

## 3. Medication Management

- Add medication records.
- Record medication names, dosage, and frequency.
- Track medication start and end dates.
- Edit and delete medication records.
- Automatically calculate medication schedule status.
- Validate required fields and dates.
- Maintain separate records for each pet.

## 4. AI Assistant Integration

The existing AI service was extended to retrieve vaccination and medication records from the SQLite database.

Supported commands include:

- Show vaccinations
- Vaccination history
- Show vaccination records
- Show medications
- Medication history
- Show medication records

The assistant also includes vaccination and medication information in the pet context prepared for future AI model integration.

The application currently operates in preview mode using database-backed responses. A generative AI model is not connected.

## 5. Object-Oriented Programming Concepts

The implementation demonstrates:

- **Classes and objects:** Vaccination and Medication models represent individual records.
- **Encapsulation:** Validation and status calculations are organized within model classes.
- **Inheritance:** VaccinationScreen and MedicationScreen inherit from the Kivy Screen class.
- **Abstraction:** Service and repository layers separate business logic from database operations.
- **Composition:** The AIService class uses vaccination, medication, and pet service objects.
- **Exception handling:** Invalid input is handled using exceptions and user-friendly messages.

## 6. Technologies Used

- Python 3.12
- Kivy
- SQLite
- Visual Studio Code
- Git and GitHub

## 7. Project Files

| File | Purpose |
|---|---|
| models/vaccination.py | Vaccination model and validation |
| models/medication.py | Medication model and validation |
| database/vaccination_repository.py | Vaccination database operations |
| database/medication_repository.py | Medication database operations |
| services/vaccination_service.py | Vaccination business logic |
| services/medication_service.py | Medication business logic |
| screens/vaccination_screen.py | Vaccination user interface |
| screens/medication_screen.py | Medication user interface |
| tests/test_vaccination_crud.py | Vaccination CRUD testing |
| tests/test_medication_crud.py | Medication CRUD testing |
| database/initialize.py | Database table initialization |
| services/ai_service.py | AI context and record retrieval integration |
| main.py | Application navigation integration |

## 8. Running the Application

Activate the project's virtual environment and run:

```bash
python main.py
```

Select Vaccinations or Medications from the navigation menu, then select a registered pet.

## 9. Testing

Testing included:

- Creating, reading, updating, and deleting records.
- Input validation.
- Date validation.
- Database persistence.
- Pet-specific record retrieval.
- Vaccination and medication status calculations.
- AI Assistant record retrieval.
- Python syntax verification.

## 10. Current Limitations

- A generative AI model is not connected.
- Medication status represents the recorded schedule, not confirmation that medication was administered.
- Automated reminder notifications are not implemented in this module.
- Mobile and iOS compatibility have not been tested.
- The application does not provide medical diagnoses or prescribe medication.

## 11. Conclusion

The Vaccination and Medication Management module provides a structured way to manage pet care records. Its layered architecture supports maintainability, database persistence, and future AI integration.