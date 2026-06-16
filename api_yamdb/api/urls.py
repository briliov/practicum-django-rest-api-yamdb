from django.urls import include, path
from rest_framework.routers import DefaultRouter

from api.views import UserViewSet, signup, token

router_v1 = DefaultRouter()
router_v1.register('users', UserViewSet, basename='users')

v1_patterns = [
    path('auth/signup/', signup, name='signup'),
    path('auth/token/', token, name='token'),
    path('', include(router_v1.urls)),
]

urlpatterns = [
    path('v1/', include(v1_patterns)),
]
