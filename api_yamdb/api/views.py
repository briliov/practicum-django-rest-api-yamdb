from django.conf import settings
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
from reviews.models import Review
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
        settings.DEFAULT_FROM_EMAIL,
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
    confirmation_code = getattr(serializer.validated_data, 'get'
                                )('confirmation_code')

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


class NoPutModelViewSet(viewsets.ModelViewSet):
    """
    Standard ModelViewSet that strictly prohibits the PUT HTTP method.
    Resource updates are enforced exclusively via partial updates using PATCH.
    """
    http_method_names = ['get', 'post', 'patch', 'delete']


class UserViewSet(NoPutModelViewSet):
    """ViewSet for managing users. Allows GET, POST, PATCH, DELETE requests."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (IsAdmin,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('username',)
    lookup_field = 'username'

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


class CreateListDestroyMixin(mixins.CreateModelMixin,
                             mixins.ListModelMixin,
                             mixins.DestroyModelMixin):
    """Mixin providing Create, List, and Destroy actions."""


class AdminManageableSlugViewSet(CreateListDestroyMixin,
                                 viewsets.GenericViewSet):
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('name',)
    lookup_field = 'slug'


class CategoryViewSet(AdminManageableSlugViewSet):
    """ViewSet that allows LIST, POST, and DELETE requests for categories."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class GenreViewSet(AdminManageableSlugViewSet):
    """ViewSet that allows LIST, POST, and DELETE requests for genres."""
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer


class TitleViewSet(NoPutModelViewSet):
    """
    ViewSet for managing titles. Allows GET, POST, PATCH, DELETE requests.
    """
    queryset = Title.objects.annotate(rating=Avg('reviews__score')
                                      ).order_by('id')
    serializer_class = Title
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = (DjangoFilterBackend, filters.SearchFilter,)
    filterset_class = TitleFilter
    search_fields = ('category', 'genre', 'name', 'year')

    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method in permissions.SAFE_METHODS:
            return TitleReadSerializer
        return TitleWriteSerializer


class ReviewViewSet(NoPutModelViewSet):
    """ViewSet for managing reviews."""
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthorOrModeratorOrAdmin]

    def _get_title(self) -> Title:
        """Helper method to retrieve the title based on title_id."""
        return get_object_or_404(Title, id=self.kwargs.get('title_id'))

    def get_queryset(self):
        """Retrieve reviews for the specific title."""
        return self._get_title().reviews.all()

    def perform_create(self, serializer):
        """Create a new review for the specific title."""
        serializer.save(author=self.request.user, title=self._get_title())


class CommentViewSet(NoPutModelViewSet):
    """ViewSet for managing comments on reviews."""
    serializer_class = CommentSerializer
    permission_classes = [IsAuthorOrModeratorOrAdmin]

    def _get_review(self):
        """
        Helper method to retrieve the review based on title_id and review_id.
        """
        return get_object_or_404(Review,
                                 id=self.kwargs.get('review_id'),
                                 title__id=self.kwargs.get('title_id'))

    def get_queryset(self):
        """Retrieve comments for the specific review."""
        return self._get_review().comments.all()

    def perform_create(self, serializer):
        """Create a new comment for the specific review."""
        serializer.save(author=self.request.user, review=self._get_review())
