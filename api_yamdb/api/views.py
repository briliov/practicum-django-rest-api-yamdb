from django.core.mail import send_mail
from django.db.models.aggregates import Avg, IntegerField
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.tokens import default_token_generator

from rest_framework.response import Response
from rest_framework.decorators import action, api_view
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework import filters, permissions, status, viewsets, mixins


from .filters import TitleFilter
from reviews.models import Review, Comment
from titles.models import Category, Genre, Title
from .permissions import IsAuthorOrModeratorOrAdmin, IsAdmin, IsAdminOrReadOnly
from .serializers import (ReviewSerializer, CommentSerializer, TokenSerializer,
                          CategorySerializer, GenreSerializer, TitleSerializer,
                          SignUpSerializer, UserMeSerializer, UserSerializer)


User = get_user_model()


@api_view(['POST'])
def signup(request):
    """Регистрация пользователя и отправка кода подтверждения."""
    serializer = SignUpSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    username = serializer.validated_data['username']
    email = serializer.validated_data['email']

    errors = {}

    if User.objects.filter(email=email).exclude(
        username=username
    ).exists():
        errors['email'] = ['Пользователь с таким email уже существует.']

    if User.objects.filter(username=username).exclude(
        email=email
    ).exists():
        errors['username'] = ['Пользователь с таким username уже существует.']

    if errors:
        return Response(errors, status=status.HTTP_400_BAD_REQUEST)

    user, created = User.objects.get_or_create(
        username=username,
        defaults={'email': email}
    )

    confirmation_code = default_token_generator.make_token(user)

    send_mail(
        'Код подтверждения YaMDb',
        f'Ваш код подтверждения: {confirmation_code}',
        'from@example.com',
        [email],
        fail_silently=True,
    )

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def token(request):
    """Получение JWT-токена."""
    serializer = TokenSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    username = serializer.validated_data['username']
    confirmation_code = serializer.validated_data['confirmation_code']

    user = get_object_or_404(User, username=username)

    if not default_token_generator.check_token(user, confirmation_code):
        return Response(
            {'detail': 'Неверный код подтверждения'},
            status=status.HTTP_400_BAD_REQUEST
        )

    token = AccessToken.for_user(user)

    return Response(
        {'token': str(token)},
        status=status.HTTP_200_OK
    )


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet для работы с пользователями."""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (IsAdmin,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('username',)
    lookup_field = 'username'
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    @action(
        methods=['GET', 'PATCH'],
        detail=False,
        permission_classes=(permissions.IsAuthenticated,)
    )
    def me(self, request):
        """Профиль текущего пользователя."""
        if request.method == 'GET':
            serializer = UserMeSerializer(request.user)
            return Response(serializer.data)

        serializer = UserMeSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class CategoryViewSet(mixins.CreateModelMixin,
                      mixins.ListModelMixin,
                      mixins.DestroyModelMixin,
                      viewsets.GenericViewSet):
    """
    ViewSet, который позволяет использовать GET, POST, DELETE запросы.
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('name', )
    lookup_field = 'slug'


class GenreViewSet(mixins.CreateModelMixin,
                   mixins.ListModelMixin,
                   mixins.DestroyModelMixin,
                   viewsets.GenericViewSet):
    """
    ViewSet, который позволяет использовать GET, POST, DELETE запросы.
    """
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('name', )
    lookup_field = 'slug'


class TitleViewSet(mixins.CreateModelMixin,
                   mixins.ListModelMixin,
                   mixins.RetrieveModelMixin,
                   mixins.UpdateModelMixin,
                   mixins.DestroyModelMixin,
                   viewsets.GenericViewSet):
    """
    ViewSet, который позволяет исспользовать весь CRUD
    """
    queryset = Title.objects.annotate(
        rating=Avg('reviews__score', output_field=IntegerField())
    ).order_by('id')
    serializer_class = TitleSerializer
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (DjangoFilterBackend, filters.SearchFilter,)
    filterset_class = TitleFilter
    search_fields = ('category', 'genre', 'name', 'year')

    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet для работы с отзывами."""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly,
                          IsAuthorOrModeratorOrAdmin]
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_queryset(self):
        title_id = self.kwargs.get('title_id')
        title = get_object_or_404(Title, id=title_id)
        return Review.objects.filter(title=title)

    def perform_create(self, serializer):
        title_id = self.kwargs.get('title_id')
        title = get_object_or_404(Title, id=title_id)
        serializer.save(author=self.request.user, title=title)


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet для работы с комментариями."""
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly,
                          IsAuthorOrModeratorOrAdmin]
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def _get_review(self):
        title_id = self.kwargs.get('title_id')
        review_id = self.kwargs.get('review_id')
        return get_object_or_404(Review,
                                 id=review_id,
                                 title__id=title_id)

    def get_queryset(self):
        return Comment.objects.filter(review=self._get_review())

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, review=self._get_review())
