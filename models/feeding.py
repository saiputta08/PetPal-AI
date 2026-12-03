import math
import re


UNICODE_FRACTIONS = {
    "½": 0.5,
    "¼": 0.25,
    "¾": 0.75,
    "⅓": 1 / 3,
    "⅔": 2 / 3,
    "⅛": 0.125,
    "⅜": 0.375,
    "⅝": 0.625,
    "⅞": 0.875,
}

PLURAL_UNITS = {
    "cup": "cups",
    "can": "cans",
    "scoop": "scoops",
    "tablet": "tablets",
    "treat": "treats",
    "piece": "pieces",
    "tbsp": "tbsp",
    "tsp": "tsp",
    "oz": "oz",
    "g": "g",
    "kg": "kg",
    "ml": "ml",
    "lb": "lbs",
}

SINGULAR_UNITS = {
    plural: singular
    for singular, plural in PLURAL_UNITS.items()
    if singular != plural
}


def parse_feeding_time(raw_time):
    """Parse common 12h/24h time strings and return canonical 'HH:MM'."""

    if not isinstance(raw_time, str) or not raw_time.strip():
        raise ValueError("Feeding time is required.")

    cleaned = raw_time.strip().lower().replace(".", "")
    cleaned = re.sub(r"\s+", " ", cleaned)

    match_12h = re.fullmatch(
        r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)",
        cleaned
    )
    if match_12h:
        hour = int(match_12h.group(1))
        minute = int(match_12h.group(2) or 0)
        period = match_12h.group(3)

        if not (1 <= hour <= 12) or not (0 <= minute <= 59):
            raise ValueError(
                "Enter a valid feeding time (e.g., 8:00 AM or 08:00)."
            )

        if period == "am":
            hour = 0 if hour == 12 else hour
        else:
            hour = 12 if hour == 12 else hour + 12

        return f"{hour:02d}:{minute:02d}"

    match_24h = re.fullmatch(r"(\d{1,2}):(\d{2})", cleaned)
    if match_24h:
        hour = int(match_24h.group(1))
        minute = int(match_24h.group(2))

        if not (0 <= hour <= 23) or not (0 <= minute <= 59):
            raise ValueError(
                "Enter a valid feeding time (e.g., 8:00 AM or 08:00)."
            )

        return f"{hour:02d}:{minute:02d}"

    raise ValueError(
        "Enter a valid feeding time (e.g., 8:00 AM or 08:00)."
    )


def format_feeding_time(canonical_time):
    """Format canonical 'HH:MM' time into '8:00 AM' style."""

    hour_str, minute_str = parse_feeding_time(canonical_time).split(":")
    hour = int(hour_str)
    minute = int(minute_str)

    period = "AM" if hour < 12 else "PM"
    display_hour = hour % 12 or 12

    return f"{display_hour}:{minute:02d} {period}"


def parse_portion_size(raw_portion):
    """Parse floats, fractions (1/2), or unicode fractions (½)."""

    if raw_portion is None or isinstance(raw_portion, bool):
        raise ValueError(
            "Portion size must be a positive number (e.g., 0.5 or 1/2)."
        )

    if isinstance(raw_portion, (int, float)):
        value = float(raw_portion)
        if not math.isfinite(value) or value <= 0:
            raise ValueError("Portion size must be greater than zero.")
        return value

    text = str(raw_portion).strip()
    if not text:
        raise ValueError(
            "Portion size must be a positive number (e.g., 0.5 or 1/2)."
        )

    if text in UNICODE_FRACTIONS:
        return UNICODE_FRACTIONS[text]

    mixed_unicode = re.fullmatch(r"(\d+)\s*([½¼¾⅓⅔⅛⅜⅝⅞])", text)
    if mixed_unicode:
        whole = int(mixed_unicode.group(1))
        frac = UNICODE_FRACTIONS[mixed_unicode.group(2)]
        return float(whole + frac)

    mixed_fraction = re.fullmatch(r"(\d+)\s+(\d+)/(\d+)", text)
    if mixed_fraction:
        whole = int(mixed_fraction.group(1))
        num = int(mixed_fraction.group(2))
        den = int(mixed_fraction.group(3))
        if den == 0:
            raise ValueError("Portion size fraction cannot divide by zero.")
        value = float(whole + (num / den))
        if value <= 0:
            raise ValueError("Portion size must be greater than zero.")
        return value

    fraction = re.fullmatch(r"(\d+)/(\d+)", text)
    if fraction:
        num = int(fraction.group(1))
        den = int(fraction.group(2))
        if den == 0:
            raise ValueError("Portion size fraction cannot divide by zero.")
        value = float(num / den)
        if value <= 0:
            raise ValueError("Portion size must be greater than zero.")
        return value

    try:
        value = float(text)
    except ValueError as error:
        raise ValueError(
            "Portion size must be a positive number (e.g., 0.5 or 1/2)."
        ) from error

    if not math.isfinite(value) or value <= 0:
        raise ValueError("Portion size must be greater than zero.")

    return value


def format_quantity(quantity):
    """Format numeric quantity cleanly without trailing .0."""

    rounded = round(float(quantity), 4)
    if rounded.is_integer():
        return str(int(rounded))
    return f"{rounded:g}"


def normalize_unit(unit):
    """Normalize common plural unit forms to singular for grouping."""

    lowered = unit.strip().lower()
    return SINGULAR_UNITS.get(lowered, lowered)


def format_portion(quantity, unit):
    """Format portion quantity and unit in natural English."""

    qty_text = format_quantity(quantity)
    clean_unit = unit.strip()
    lowered = clean_unit.lower()
    singular = SINGULAR_UNITS.get(lowered, lowered)

    if float(quantity) > 1 and singular in PLURAL_UNITS:
        display_unit = PLURAL_UNITS[singular]
    elif float(quantity) <= 1 and lowered in SINGULAR_UNITS:
        display_unit = SINGULAR_UNITS[lowered]
    else:
        display_unit = clean_unit

    return f"{qty_text} {display_unit}"


class FeedingSchedule:
    """Represents a scheduled meal for a pet."""

    def __init__(
        self,
        pet_id,
        meal_name,
        feeding_time,
        food_type,
        portion_size,
        portion_unit,
        notes=None,
        feeding_id=None
    ):
        self.feeding_id = feeding_id
        self.pet_id = pet_id
        self.meal_name = meal_name
        self.feeding_time = feeding_time
        self.food_type = food_type
        self.portion_size = portion_size
        self.portion_unit = portion_unit
        self.notes = notes

        self.validate()

    def validate(self):
        """Validate feeding schedule fields and normalize time/portion."""

        if not self.pet_id:
            raise ValueError("Please select a pet.")

        if not isinstance(self.meal_name, str) or not self.meal_name.strip():
            raise ValueError("Meal name is required.")
        self.meal_name = self.meal_name.strip()

        self.feeding_time = parse_feeding_time(self.feeding_time)

        if not isinstance(self.food_type, str) or not self.food_type.strip():
            raise ValueError("Food type is required.")
        self.food_type = self.food_type.strip()

        self.portion_size = parse_portion_size(self.portion_size)

        if (
            not isinstance(self.portion_unit, str)
            or not self.portion_unit.strip()
        ):
            raise ValueError("Portion unit is required (e.g., cup, grams).")
        self.portion_unit = self.portion_unit.strip()

    def formatted_time(self):
        """Return user-friendly 12-hour formatted time."""
        return format_feeding_time(self.feeding_time)

    def formatted_portion(self):
        """Return formatted portion size and unit."""
        return format_portion(self.portion_size, self.portion_unit)

    def __str__(self):
        return (
            f"{self.meal_name} at {self.formatted_time()} - "
            f"{self.formatted_portion()} of {self.food_type}"
        )
