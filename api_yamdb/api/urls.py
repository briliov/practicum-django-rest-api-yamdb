from django.urls import include, path
from rest_framework.routers import DefaultRouter

from api.views import (
    UserViewSet, signup, token,
    CategoryViewSet, GenreViewSet, TitleViewSet)


router_v1 = DefaultRouter()
router_v1.register('users', UserViewSet, basename='users')
router_v1.register(r'categories', CategoryViewSet, basename='categories')
router_v1.register(r'genres', GenreViewSet, basename='genres')
router_v1.register(r'titles', TitleViewSet, basename='titles')

v1_patterns = [
    path('auth/signup/', signup, name='signup'),
    path('auth/token/', token, name='token'),
    path('', include(router_v1.urls)),
]

urlpatterns = [
    path('v1/', include(v1_patterns)),
]
