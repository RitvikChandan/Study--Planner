"""
validators.py  --  Input validation helpers (Member 1)

Every function keeps asking until the user gives a valid value, so the
rest of the program never receives bad input.
"""

from datetime import datetime


def get_text(prompt):
    """Ask for a non-empty piece of text (commas are removed to keep CSV safe)."""
    while True:
        value = input(prompt).strip().replace(",", " ")
        if value:
            return value
        print("  ! Input cannot be empty. Please try again.")


def get_int(prompt, low, high):
    """Ask for a whole number between low and high (inclusive)."""
    while True:
        text = input(prompt).strip()
        try:
            number = int(text)
        except ValueError:
            print("  ! Please enter a whole number.")
            continue
        if low <= number <= high:
            return number
        print(f"  ! Number must be between {low} and {high}.")


def get_float(prompt, low, high):
    """Ask for a decimal number between low and high (inclusive)."""
    while True:
        text = input(prompt).strip()
        try:
            number = float(text)
        except ValueError:
            print("  ! Please enter a number (for example 2 or 1.5).")
            continue
        if low <= number <= high:
            return number
        print(f"  ! Number must be between {low} and {high}.")


def get_date(prompt, min_date=None):
    """Ask for a date in YYYY-MM-DD format. Optionally reject dates before min_date."""
    while True:
        text = input(prompt).strip()
        try:
            value = datetime.strptime(text, "%Y-%m-%d").date()
        except ValueError:
            print("  ! Use the format YYYY-MM-DD (for example 2026-11-20).")
            continue
        if min_date is not None and value < min_date:
            print(f"  ! Date cannot be before {min_date}.")
            continue
        return value


def get_choice(prompt, options):
    """Ask the user to type one of the allowed options (case-insensitive)."""
    allowed = [o.lower() for o in options]
    while True:
        value = input(prompt).strip().lower()
        if value in allowed:
            return value
        print("  ! Please choose one of:", ", ".join(options))
