from datetime import date


HEALTH_CATEGORIES = (
    "Vet Visit",
    "Vaccination",
    "Medication",
    "Symptom",
    "Allergy",
    "Surgery / Procedure",
    "Dental",
    "Other",
)


def normalize_category(raw_category):
    """Normalize category text to a supported health record category."""

    if not isinstance(raw_category, str) or not raw_category.strip():
        raise ValueError("Category is required.")

    cleaned = raw_category.strip().lower()
    for category in HEALTH_CATEGORIES:
        if category.lower() == cleaned:
            return category

    raise ValueError(
        "Choose a valid category: " + ", ".join(HEALTH_CATEGORIES) + "."
    )


class HealthRecord:
    """Represents a pet health history entry."""

    def __init__(
        self,
        pet_id,
        category,
        record_date,
        title,
        notes=None,
        record_id=None
    ):
        self.record_id = record_id
        self.pet_id = pet_id
        self.category = category
        self.record_date = record_date
        self.title = title
        self.notes = notes

        self.validate()

    def validate(self):
        """Validate health record information."""

        if not self.pet_id:
            raise ValueError("Please select a pet.")

        self.category = normalize_category(self.category)

        if not isinstance(self.record_date, str) or not self.record_date.strip():
            raise ValueError("Use date format YYYY-MM-DD.")

        self.record_date = self.record_date.strip()

        try:
            parsed = date.fromisoformat(self.record_date)
        except (ValueError, TypeError) as error:
            raise ValueError("Use date format YYYY-MM-DD.") from error

        if parsed.isoformat() != self.record_date:
            raise ValueError("Use date format YYYY-MM-DD.")

        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Record title is required.")
        self.title = self.title.strip()

    def preview_notes(self, max_length=90):
        """Return a short preview of notes for list cards."""

        if not self.notes:
            return "No notes recorded."

        single_line = " ".join(self.notes.split())
        if len(single_line) <= max_length:
            return single_line

        return single_line[: max_length - 3].rstrip() + "..."

    def __str__(self):
        return f"{self.category} — {self.title} ({self.record_date})"
