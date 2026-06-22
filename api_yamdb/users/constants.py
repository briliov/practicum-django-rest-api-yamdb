"""Constants for the users app."""

USER = 'user'
MODERATOR = 'moderator'
ADMIN = 'admin'

ROLE_CHOICES = (
    (USER, 'Пользователь'),
    (MODERATOR, 'Модератор'),
    (ADMIN, 'Администратор'),
)

MAX_EMAIL_LENGTH = 254
MAX_ROLE_LENGTH = 20
