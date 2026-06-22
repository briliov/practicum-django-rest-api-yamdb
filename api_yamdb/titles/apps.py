"""Configuration for the API app."""
from django.apps import AppConfig


class TitlesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'titles'
    verbose_name = 'Titles'
