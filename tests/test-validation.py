
import sys
from pathlib import Path

# Add the project root to Python's import path.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import validate_registration, validate_entry
from datetime import date

# Registration tests
assert validate_registration(
    "test_user", "test@example.com",
    "StrongPass123!", "StrongPass123!"
) == []

assert validate_registration(
    "ab!", "test@example.com",
    "StrongPass123!", "StrongPass123!"
)

assert validate_registration(
    "test_user", "not-an-email",
    "StrongPass123!", "StrongPass123!"
)

assert validate_registration(
    "test_user", "test@example.com",
    "short", "short"
)

assert validate_registration(
    "test_user", "test@example.com",
    "StrongPass123!", "DifferentPass123!"
)

# Diary entry tests
assert validate_entry(
    "My first entry", date.today().isoformat(),
    "Today was a good day."
) == []

assert validate_entry(
    "", date.today().isoformat(), "Some diary content"
)

assert validate_entry(
    "My entry", "not-a-date", "Some diary content"
)

assert validate_entry(
    "A" * 121, date.today().isoformat(), "Some diary content"
)

assert validate_entry(
    "My entry", date.today().isoformat(), "A" * 20001
)

print("All validation tests passed!")
