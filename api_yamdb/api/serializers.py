import re

from django.contrib.auth import get_user_model
from rest_framework import serializers

from titles.models import Category, Genre, Title

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для модели User."""

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name',
            'bio', 'role'
        )

    def validate_username(self, value):
        """Проверяет username."""
        if value == 'me':
            raise serializers.ValidationError(
                'Использовать имя "me" запрещено.'
            )
        if self.instance and self.instance.username != value:
            if User.objects.filter(username=value).exists():
                raise serializers.ValidationError(
                    'Пользователь с таким username уже существует.'
                )
        return value

    def validate_email(self, value):
        """Проверяет email."""
        if self.instance and self.instance.email != value:
            if User.objects.filter(email=value).exists():
                raise serializers.ValidationError(
                    'Пользователь с таким email уже существует.'
                )
        return value


class UserMeSerializer(UserSerializer):
    """Сериализатор для эндпоинта /users/me/."""

    role = serializers.CharField(read_only=True)


class SignUpSerializer(serializers.Serializer):
    """Сериализатор для регистрации."""

    email = serializers.EmailField(max_length=254)
    username = serializers.CharField(max_length=150)

    def validate_username(self, value):
        """Проверяет username."""
        if value == 'me':
            raise serializers.ValidationError(
                'Использовать имя "me" запрещено.'
            )
        if not re.match(r'^[\w.@+-]+\Z', value):
            raise serializers.ValidationError(
                'Username содержит недопустимые символы.'
            )
        return value


class TokenSerializer(serializers.Serializer):
    """Сериализатор для получения токена."""

    username = serializers.CharField(max_length=150)
    confirmation_code = serializers.CharField()


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для модели Category."""

    class Meta:
        model = Category
        fields = ('name', 'slug')


class GenreSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Genres."""

    class Meta:
        model = Genre
        fields = ('name', 'slug')


class TitleSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Title."""
    rating = serializers.IntegerField(read_only=True, required=False)
    category = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Category.objects.all()
    )
    genre = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Genre.objects.all(),
        many=True
    )

    class Meta:
        model = Title
        fields = ('id', 'name', 'category', 'year', 'genre', 'description',
                  'rating')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['category'] = (CategorySerializer(instance.category).data
                            if instance.category else None)
        data['genre'] = GenreSerializer(instance.genre.all(), many=True).data
        return data
