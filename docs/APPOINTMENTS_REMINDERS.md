# Vet Appointments and Reminders

Sanjana's PetPal-AI module.

## Features
- Create, list, edit and delete vet appointments for an existing pet.
- Validate required fields and ISO date/time formats.
- Store appointments in SQLite and associate each with `Pets.pet_id`.
- Create, list, edit and delete one in-app reminder per appointment.
- Show the pet and appointment details alongside each reminder.
- Automatically delete a reminder when its linked appointment is deleted.
- Keep reminders saved when the application closes and reopens.

## Input formats
- Appointment date: `YYYY-MM-DD` (example: `2027-01-15`)
- Appointment time: `HH:MM` in 24-hour format (example: `10:30`)
- Reminder date and time: `YYYY-MM-DD HH:MM` (example: `2027-01-14 10:30`)

## Files added
- `models/appointment.py`
- `models/reminder.py`
- `database/appointment_repository.py`
- `database/reminder_repository.py`
- `services/appointment_service.py`
- `services/reminder_service.py`
- `screens/appointment_screen.py`
- `screens/reminder_screen.py`
- `tests/test_appointment_reminder.py`

## Existing files updated
- `database/initialize.py` creates the new tables after `Pets`.
- `main.py` registers the new appointment and reminder screens instead of placeholders.

## Run the application
From the project folder, activate your Python environment, install dependencies, then run:

```bash
python -m pip install -r requirements.txt
python main.py
```

The app initializes the database automatically on startup. Existing pet profiles are used in the pet selector.

## Run the focused tests
```bash
python -m unittest discover -s tests -p "test_appointment_reminder.py" -v
```

The tests use a temporary SQLite database and do not change the user's normal PetPal database.

## Reminder behavior
The first version provides reminders visible inside the app. It does not send operating-system push notifications. When an appointment is rescheduled, open Reminders and edit its reminder time. Deleting an appointment automatically deletes its linked reminder through SQLite's foreign-key cascade.
