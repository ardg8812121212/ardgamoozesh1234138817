from django.urls import path
from . import views

app_name = 'content_creator'

urlpatterns = [
    path('', views.index, name='index'),
    path('create/<str:content_type>/', views.create_content, name='create_content'),
    path('generate/', views.generate_content, name='generate_content'),
    path('history/', views.content_history, name='history'),
    path('download/<int:content_id>/', views.download_content, name='download_content'),
    path('delete/<int:content_id>/', views.delete_content, name='delete_content'),
    path('templates/', views.templates_view, name='templates'),
    path('create-template/', views.create_template, name='create_template'),
]