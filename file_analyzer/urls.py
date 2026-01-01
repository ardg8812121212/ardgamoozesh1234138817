from django.urls import path
from . import views

app_name = 'file_analyzer'

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.upload_file, name='upload'),
    path('analyze/<int:file_id>/', views.analyze_file, name='analyze'),
    path('chat/<int:file_id>/', views.chat_with_file, name='chat'),
    path('api/analyze/', views.api_analyze_file, name='api_analyze'),
    path('api/chat/', views.api_chat_with_file, name='api_chat'),
]
