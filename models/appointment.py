from datetime import date, time


class Appointment:
    """Represents a veterinary appointment for a registered pet."""

    def __init__(self, pet_id, appointment_date, appointment_time,
                 clinic_name, reason, notes=None, appointment_id=None):
        self.appointment_id = appointment_id
        self.pet_id = pet_id
        self.appointment_date = appointment_date
        self.appointment_time = appointment_time
        self.clinic_name = clinic_name
        self.reason = reason
        self.notes = notes

    def validate(self):
        if not self.pet_id:
            raise ValueError("Please select a pet.")
        if not self.clinic_name or not self.clinic_name.strip():
            raise ValueError("Clinic or vet name is required.")
        if not self.reason or not self.reason.strip():
            raise ValueError("Reason for the visit is required.")
        try:
            date.fromisoformat(self.appointment_date)
        except (ValueError, TypeError):
            raise ValueError("Enter a valid appointment date (YYYY-MM-DD).")
        try:
            time.fromisoformat(self.appointment_time)
        except (ValueError, TypeError):
            raise ValueError("Enter a valid time (HH:MM, 24-hour format).")

    def __str__(self):
        return f"{self.appointment_date} {self.appointment_time} - {self.clinic_name}"
