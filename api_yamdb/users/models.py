"""Models for the users app."""
from django.contrib.auth.models import AbstractUser
from django.db import models

from .constants import (
    ADMIN,
    MODERATOR,
    USER,
    MAX_EMAIL_LENGTH,
    MAX_ROLE_LENGTH,
    ROLE_CHOICES,
)


class User(AbstractUser):
    """Custom user model."""

    email = models.EmailField(
        'Email address',
        max_length=MAX_EMAIL_LENGTH,
        unique=True,
    )
    bio = models.TextField(
        'Biography',
        blank=True,
    )
    role = models.CharField(
        'Role',
        max_length=MAX_ROLE_LENGTH,
        choices=ROLE_CHOICES,
        default=USER,
    )

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ('username',)

    def __str__(self):
        """Textual representation of the user."""
        return self.username

    @property
    def is_admin(self):
        """Checks if the user is an administrator."""
        return self.role == ADMIN or self.is_superuser

    @property
    def is_moderator(self):
        """Checks if the user is a moderator."""
        return self.role == MODERATOR
