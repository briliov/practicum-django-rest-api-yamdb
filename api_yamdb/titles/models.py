"""Models for the titles app."""
from django.db import models

from .validators import validate_year
from .constansts import MAX_LENGTH_NAME


class NameModel(models.Model):
    """Abstract model for name field."""

    name = models.CharField(max_length=MAX_LENGTH_NAME,
                            verbose_name='Name')

    def __str__(self):
        return self.name

    class Meta:
        abstract = True


class NameSlugModel(NameModel):
    """Abstract model for name and slug fields."""

    slug = models.SlugField(unique=True,
                            verbose_name='Slug')

    class Meta:
        abstract = True


class Category(NameSlugModel):
    """Model for the Category."""

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'


class Genre(NameSlugModel):
    """Model for the Genre."""

    class Meta:
        verbose_name = 'Genre'
        verbose_name_plural = 'Genres'


class Title(NameModel):
    """Model for the Title."""
    year = models.SmallIntegerField(verbose_name='Year of Release',
                                    validators=[validate_year,])
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        related_name='titles',
        blank=True,
        null=True,
        verbose_name='Category'
    )
    genre = models.ManyToManyField(
        Genre,
        related_name='titles',
        verbose_name='Genres'
    )
    description = models.CharField(
        max_length=MAX_LENGTH_NAME,
        blank=True,
        default='',
        verbose_name='Title Description'
    )

    class Meta:
        verbose_name = 'Title'
        verbose_name_plural = 'Titles'
