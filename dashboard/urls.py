
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_home, name='dashboard_home'),
]

from django.urls import path
from . import views

urlpatterns = [
    # Existing Dashboard URL
    path('', views.dashboard_home, name='dashboard_home'),

    # New User Management URL
    path('users/', views.user_management, name='user_management'),
]