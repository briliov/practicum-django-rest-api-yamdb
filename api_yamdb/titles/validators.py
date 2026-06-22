"""Validators for the Titles app."""

import datetime

from django.core.exceptions import ValidationError


def validate_year(value):
    """Validator for the year of release."""
    if value > datetime.datetime.now().year:
        raise ValidationError(
            f'Year of release cannot be greater than the current year: '
            f'{datetime.datetime.now().year}.'
        )
