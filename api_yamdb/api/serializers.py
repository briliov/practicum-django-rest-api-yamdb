"""Serializers for the API endpoints of the project."""

import datetime
import re

from django.contrib.auth import get_user_model
from rest_framework import serializers

from titles.models import Category, Genre, Title
from reviews.models import Review, Comment

from .constants import (
    MAX_USERNAME_LENGTH,
    MAX_EMAIL_LENGTH,
    MIN_SCORE_VALUE,
    MAX_SCORE_VALUE,
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for the User model."""

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name',
            'bio', 'role'
        )

    def validate_username(self, value):
        """Validates the username."""
        if value == 'me':
            raise serializers.ValidationError(
                'Username "me" is not allowed.'
            )
        if self.instance and self.instance.username != value:
            if User.objects.filter(username=value).exists():
                raise serializers.ValidationError(
                    'User with this username already exists.'
                )
        return value

    def validate_email(self, value):
        """Validates the email."""
        if self.instance and self.instance.email != value:
            if User.objects.filter(email=value).exists():
                raise serializers.ValidationError(
                    'User with this email already exists.'
                )
        return value


class UserMeSerializer(UserSerializer):
    """Serializer for the /users/me/ endpoint."""
    role = serializers.CharField(read_only=True)


class SignUpSerializer(serializers.Serializer):
    """Serializer for registration."""
    email = serializers.EmailField(max_length=MAX_EMAIL_LENGTH)
    username = serializers.CharField(max_length=MAX_USERNAME_LENGTH)

    def validate_username(self, value):
        """Validates the username."""
        if value == 'me':
            raise serializers.ValidationError(
                'Username "me" is not allowed.'
            )
        if not re.match(r'^[\w.@+-]+\Z', value):
            raise serializers.ValidationError(
                'Username contains invalid characters.'
            )
        return value


class TokenSerializer(serializers.Serializer):
    """Serializer for obtaining a token."""
    username = serializers.CharField(max_length=MAX_USERNAME_LENGTH)
    confirmation_code = serializers.CharField()


class BaseCategoryGenreSerializer(serializers.ModelSerializer):
    """Base serializer for Category and Genre models."""

    class Meta:
        fields = ('name', 'slug')


class CategorySerializer(BaseCategoryGenreSerializer):
    """Serializer for the Category model."""

    class Meta(BaseCategoryGenreSerializer.Meta):
        model = Category


class GenreSerializer(BaseCategoryGenreSerializer):
    """Serializer for the Genre model."""

    class Meta(BaseCategoryGenreSerializer.Meta):
        model = Genre


class BaseTitleSerializer(serializers.ModelSerializer):
    """Base serializer for Title model (common fields)."""
    rating = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Title
        fields = ('id', 'name', 'year', 'description', 'genre', 'category',
                  'rating')


class TitleReadSerializer(BaseTitleSerializer):
    """Serializer for reading Title instances."""
    category = CategorySerializer()
    genre = GenreSerializer(many=True)


class TitleWriteSerializer(BaseTitleSerializer):
    """Serializer for creating/updating Title instances."""
    category = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Category.objects.all(),
        required=True
    )
    genre = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Genre.objects.all(),
        many=True,
        required=True
    )

    def validate_year(self, value):
        """Validates the release year."""
        if value > datetime.datetime.now().year:
            raise serializers.ValidationError(
                'The release year cannot be greater than the current year.'
            )
        return value

    def validate(self, attrs):
        """Validates the presence of genres and categories."""
        if self.partial:
            return attrs
        for field in ['name', 'year', 'category', 'genre']:
            if field not in attrs or not attrs[field]:
                raise serializers.ValidationError(
                    f'Field "{field}" is required.'
                )
        return attrs

    def to_representation(self, instance):
        """Represenation for Title"""
        if not hasattr(instance, 'rating'):
            instance.rating = None
        return TitleReadSerializer(instance, context=self.context).data


class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for the Review model."""
    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True
    )

    class Meta:
        model = Review
        fields = ('id', 'text', 'author', 'score', 'pub_date')

    def validate_score(self, value):
        """Validates the score to be between 1 and 10."""
        if value < MIN_SCORE_VALUE or value > MAX_SCORE_VALUE:
            raise serializers.ValidationError(
                'Score must be between 1 and 10'
            )
        return value

    def validate(self, data):
        """Validates that a user can only leave one review per title."""
        request = self.context.get('request')

        if not request or request.method != 'POST':
            return data

        view = self.context.get('view')
        title_id = getattr(view, 'kwargs', {}).get('title_id')

        if Review.objects.filter(
            author=request.user,
            title_id=title_id
        ).exists():
            raise serializers.ValidationError(
                'You have already left a review for this title'
            )
        return data


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for the Comment model."""
    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True
    )

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date')
        read_only_fields = ('review',)
