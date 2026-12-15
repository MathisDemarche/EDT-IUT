"""Input validation helpers for homework and course-mark routes."""

from datetime import datetime


def homework_text(value, name, maximum, required=False):
    value = str(value or "").strip()
    if required and not value:
        raise ValueError(f"{name} obligatoire.")
    if len(value) > maximum:
        raise ValueError(f"{name} trop long.")
    return value


def homework_date(value):
    value = str(value or "").strip()
    if not value:
        return ""
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError as error:
        raise ValueError("Date d'échéance invalide.") from error
