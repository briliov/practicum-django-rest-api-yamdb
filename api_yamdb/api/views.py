from django.core.mail import send_mail
from django.db.models.aggregates import Avg
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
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
                          CategorySerializer, GenreSerializer,
                          TitleReadSerializer, TitleWriteSerializer,
                          SignUpSerializer, UserMeSerializer, UserSerializer)


User = get_user_model()


@api_view(['POST'])
def signup(request):
    """Register a new user and send a confirmation code to their email."""
    serializer = SignUpSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    username = getattr(serializer.validated_data, 'get')('username')
    email = getattr(serializer.validated_data, 'get')('email')

    errors = {}

    if User.objects.filter(email=email).exclude(
        username=username
    ).exists():
        errors['email'] = ['User with this email already exists.']

    if User.objects.filter(username=username).exclude(
        email=email
    ).exists():
        errors['username'] = ['User with this username already exists.']

    if errors:
        return Response(errors, status=status.HTTP_400_BAD_REQUEST)

    user, created = User.objects.get_or_create(
        username=username,
        defaults={'email': email}
    )

    confirmation_code = default_token_generator.make_token(user)

    send_mail(
        'Your confirmation code for YaMDb',
        f'Your confirmation code for YaMDb: {confirmation_code}',
        'from@example.com',
        [email],
        fail_silently=True,
    )

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def token(request):
    """Generate a token for the user based on the confirmation code."""
    serializer = TokenSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    username = getattr(serializer.validated_data, 'get')('username')
    confirmation_code = getattr(serializer.validated_data, 'get')('confirmation_code')

    user = get_object_or_404(User, username=username)

    if not default_token_generator.check_token(user, confirmation_code):
        return Response(
            {'detail': 'Not correct confirmation code.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    token = AccessToken.for_user(user)

    return Response(
        {'token': str(token)},
        status=status.HTTP_200_OK
    )


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for managing users. Allows GET, POST, PATCH, DELETE requests."""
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
        """Profile of the current user."""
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
    """ViewSet that allows using GET, POST, DELETE requests for categories."""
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
    """ViewSet that allows using GET, POST, DELETE requests for genres."""
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('name', )
    lookup_field = 'slug'


class TitleViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet
):
    """ViewSet for managing titles. Allows GET, POST, PATCH, DELETE requests."""
    queryset = Title.objects.annotate(
        rating=Avg('reviews__score')
    ).order_by('id')
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (DjangoFilterBackend, filters.SearchFilter,)
    filterset_class = TitleFilter
    search_fields = ('category', 'genre', 'name', 'year')
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method in permissions.SAFE_METHODS:
            return TitleReadSerializer
        return TitleWriteSerializer

    def create(self, request, *args, **kwargs):
        """Handle creation and return response via ReadSerializer for Postman."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        read_serializer = TitleReadSerializer(serializer.instance)
        return Response(read_serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        """Handle update and return response via ReadSerializer for Postman."""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        read_serializer = TitleReadSerializer(serializer.instance)
        return Response(read_serializer.data)


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet for managing reviews."""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly,
                          IsAuthorOrModeratorOrAdmin]
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def _get_title(self):
        """Helper method to retrieve the title based on title_id."""
        title_id = self.kwargs.get('title_id')
        return get_object_or_404(Title, id=title_id)

    def get_queryset(self):
        """Retrieve reviews for the specific title."""
        return Review.objects.filter(title=self._get_title())

    def perform_create(self, serializer):
        """Create a new review for the specific title."""
        serializer.save(author=self.request.user, title=self._get_title())


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing comments on reviews."""
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly,
                          IsAuthorOrModeratorOrAdmin]
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def _get_review(self):
        """Helper method to retrieve the review based on title_id and review_id."""
        title_id = self.kwargs.get('title_id')
        review_id = self.kwargs.get('review_id')
        return get_object_or_404(Review,
                                 id=review_id,
                                 title__id=title_id)

    def get_queryset(self):
        """Retrieve comments for the specific review."""
        return Comment.objects.filter(review=self._get_review())

    def perform_create(self, serializer):
        """Create a new comment for the specific review."""
        serializer.save(author=self.request.user, review=self._get_review())
