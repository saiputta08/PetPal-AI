import sqlite3
from datetime import date

from models.appointment import Appointment
from database.appointment_repository import (
    add_appointment, get_appointments_by_pet, get_appointment_by_id,
    update_appointment, delete_appointment
)


class AppointmentService:
    """Validates and manages veterinary appointments."""

    @staticmethod
    def prepare(data):
        data = dict(data)
        for field in ("clinic_name", "reason"):
            data[field] = (data.get(field) or "").strip()
        data["notes"] = (data.get("notes") or "").strip() or None
        item = Appointment(**data)
        item.validate()
        return item

    def add(self, **data):
        data.pop("appointment_id", None)
        item = self.prepare(data)
        try:
            add_appointment(item)
        except sqlite3.IntegrityError as error:
            raise ValueError("Please select an existing pet.") from error
        return item

    def list_for_pet(self, pet_id):
        return get_appointments_by_pet(pet_id)

    def find(self, appointment_id):
        item = get_appointment_by_id(appointment_id)
        if item is None:
            raise ValueError("Appointment not found.")
        return item

    def edit(self, appointment_id, **changes):
        item = self.find(appointment_id)
        data = vars(item).copy()
        changes.pop("appointment_id", None)
        changes.pop("pet_id", None)
        data.update(changes)
        updated = self.prepare(data)
        if not update_appointment(updated):
            raise ValueError("Unable to update appointment.")
        return updated

    def remove(self, appointment_id):
        if not delete_appointment(appointment_id):
            raise ValueError("Appointment not found.")
        return True
