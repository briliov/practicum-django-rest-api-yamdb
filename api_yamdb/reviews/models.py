"""Models for the reviews app."""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

from users.models import User
from titles.models import Title
from .constants import MIN_SCORE, MAX_SCORE, MAX_PREVIEW_TEXT_LENGTH


class UserContent(models.Model):
    """Abstract base model for Review and Comment."""
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='%(class)ss',
        verbose_name='Author'
    )
    text = models.TextField(
        'Text'
    )
    pub_date = models.DateTimeField(
        'Publication date',
        auto_now_add=True
    )

    class Meta:
        abstract = True
        ordering = ('-pub_date',)

    def __str__(self):
        return self.text[:MAX_PREVIEW_TEXT_LENGTH]


class Review(UserContent):
    """Model for the Review."""
    title = models.ForeignKey(
        Title,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Review'
    )
    score = models.PositiveSmallIntegerField(
        'Score',
        validators=[MinValueValidator(MIN_SCORE), MaxValueValidator(MAX_SCORE)]
    )

    class Meta(UserContent.Meta):
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        constraints = [
            models.UniqueConstraint(
                fields=['title', 'author'],
                name='unique_review'
            )
        ]


class Comment(UserContent):
    """Model for the Comment."""
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Review'
    )

    class Meta(UserContent.Meta):
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'
