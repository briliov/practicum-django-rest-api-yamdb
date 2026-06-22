"""Models for the reviews app."""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

from titles.models import Title
from users.models import User

# Константы
MIN_SCORE = 1
MAX_SCORE = 10
MAX_PREVIEW_TEXT_LENGTH = 50


class BaseReviewComment(models.Model):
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

    def __str__(self):
        return self.text[:MAX_PREVIEW_TEXT_LENGTH]


class Review(BaseReviewComment):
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

    class Meta():
        ordering = ('-pub_date',)
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        constraints = [
            models.UniqueConstraint(
                fields=['title', 'author'],
                name='unique_review'
            )
        ]


class Comment(BaseReviewComment):
    """Model for the Comment."""
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Review'
    )

    class Meta():
        ordering = ('-pub_date',)
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'
