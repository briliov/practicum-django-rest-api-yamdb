import datetime
import re

from django.contrib.auth import get_user_model
from rest_framework import serializers

from titles.models import Category, Genre, Title
from reviews.models import Review, Comment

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
        """Проверяет наличие жанров и категорий."""
        if self.partial:
            return attrs
        for field in ['name', 'year', 'category', 'genre']:
            if field not in attrs or not attrs[field]:
                raise serializers.ValidationError(
                    f'Поле "{field}" обязательно для заполнения.'
                )
        return attrs

    def validate_year(self, value):
        """Проверяет год выпуска."""
        if value > datetime.datetime.now().year:
            raise serializers.ValidationError(
                'Год выпуска не может быть больше текущего года.'
            )
        return value

    class Meta:
        model = Title
        fields = ('id', 'name', 'year', 'rating', 'description', 'genre',
                  'category')


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True
    )
    title = serializers.SlugRelatedField(
        slug_field='id',
        read_only=True
    )

    class Meta:
        model = Review
        fields = ('id', 'text', 'author', 'score', 'pub_date', 'title')
        read_only_fields = ('title',)

    def validate_score(self, value):
        if value < 1 or value > 10:
            raise serializers.ValidationError(
                'Оценка должна быть от 1 до 10'
            )
        return value

    def validate(self, data):
        """Проверка: пользователь может оставить только один отзыв на произведение."""
        request = self.context.get('request')
        if request and request.method == 'POST':
            title_id = self.context.get('view').kwargs.get('title_id')
            if Review.objects.filter(
                author=request.user,
                title_id=title_id
            ).exists():
                raise serializers.ValidationError(
                    'Вы уже оставили отзыв на это произведение'
                )
        return data


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True
    )

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date')
        read_only_fields = ('review',)

    def to_representation(self, instance):
        """Гарантируем, что поле review отсутствует в ответе."""
        data = super().to_representation(instance)
        data.pop('review', None)
        return data
