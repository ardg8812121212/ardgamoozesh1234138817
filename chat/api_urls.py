from django.urls import path
from . import views

app_name = 'chat_api'

urlpatterns = [
    path('send-message/', views.send_message, name='send_message'),
    path('edit-message/', views.edit_message, name='edit_message'),
    path('google-search/', views.google_search, name='google_search'),
    path('save-settings/', views.save_settings, name='save_settings'),
]
