from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('manage/', views.manage_dashboard, name='manage_dashboard'),
]
