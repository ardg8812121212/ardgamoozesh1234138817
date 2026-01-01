from django.urls import path
from . import views

app_name = 'image_generator'

urlpatterns = [
    path('', views.index, name='index'),
    path('generate/', views.generate_image, name='generate'),
    path('api/generate/', views.api_generate_image, name='api_generate'),
    path('history/', views.image_history, name='history'),
    path('delete/<int:image_id>/', views.delete_image, name='delete'),
]
