"""Admin configuration for the reviews app."""

from django.contrib import admin

from .models import Review, Comment
from .constants import MAX_PREVIEW_TEXT_LENGTH


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin interface for the Review model."""
    list_display = (
        'id',
        'text_preview',
        'author',
        'score',
        'pub_date',
        'title'
    )
    list_filter = ('author', 'title', 'pub_date')
    search_fields = ('text', 'author__username', 'title__name')
    readonly_fields = ('pub_date',)
    ordering = ('-pub_date',)

    @admin.display(description='Review text preview')
    def text_preview(self, obj):
        """Returns the first 50 characters of the review text."""
        return obj.text[:MAX_PREVIEW_TEXT_LENGTH] if obj.text else ''


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin interface for the Comment model."""
    list_display = (
        'id',
        'text_preview',
        'author',
        'pub_date',
        'review'
    )
    list_filter = ('author', 'review', 'pub_date')
    search_fields = ('text', 'author__username', 'review__text')
    readonly_fields = ('pub_date',)
    ordering = ('-pub_date',)

    @admin.display(description='Review text preview')
    def text_preview(self, obj):
        """Returns the first 50 characters of the comment text."""
        return obj.text[:MAX_PREVIEW_TEXT_LENGTH] if obj.text else ''
