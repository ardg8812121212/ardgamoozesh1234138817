from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.home, name='home'),
    path('chat/', views.chat_interface, name='chat'),
    path('settings/', views.settings_view, name='settings'),
    path('api-settings/', views.user_api_settings, name='api_settings'),
    path('profile-settings/', views.user_profile_settings, name='profile_settings'),
    path('api-stats/', views.api_usage_stats, name='api_stats'),
    path('about/', views.about, name='about'),
    path('help/', views.help_view, name='help'),
]
