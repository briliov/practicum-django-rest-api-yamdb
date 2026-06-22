"""Serializers for the API endpoints of the project."""

import datetime
import re

from django.contrib.auth import get_user_model
from rest_framework import serializers

from titles.models import Category, Genre, Title
from reviews.models import Review, Comment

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
    email = serializers.EmailField(max_length=254)
    username = serializers.CharField(max_length=150)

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
    username = serializers.CharField(max_length=150)
    confirmation_code = serializers.CharField()


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for the Category model."""

    class Meta:
        model = Category
        fields = ('name', 'slug')


class GenreSerializer(serializers.ModelSerializer):
    """Serializer for the Genre model."""

    class Meta:
        model = Genre
        fields = ('name', 'slug')


class TitleSerializer(serializers.ModelSerializer):
    """Serializer for the Title model."""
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
    rating = serializers.IntegerField(read_only=True, required=False)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['rating'] = getattr(instance, 'rating', None)
        data['category'] = CategorySerializer(instance.category).data
        data['genre'] = GenreSerializer(instance.genre.all(), many=True).data
        return data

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

    def validate_year(self, value):
        """Validates the release year."""
        if value > datetime.datetime.now().year:
            raise serializers.ValidationError(
                'The release year cannot be greater than the current year.')
        return value

    class Meta:
        model = Title
        fields = ('id', 'name', 'year', 'rating', 'description', 'genre',
                  'category')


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
        if value < 1 or value > 10:
            raise serializers.ValidationError(
                'Score must be between 1 and 10'
            )
        return value

    def validate(self, data):  # type: ignore
        """Validates that a user can only leave one review per title."""
        request = self.context.get('request')
        if request and request.method == 'POST':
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
