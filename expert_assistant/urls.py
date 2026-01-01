from django.urls import path
from . import views

app_name = 'expert_assistant'

urlpatterns = [
    path('', views.index, name='index'),
    path('math/', views.math_expert, name='math'),
    path('physics/', views.physics_expert, name='physics'),
    path('chemistry/', views.chemistry_expert, name='chemistry'),
    path('programming/', views.programming_expert, name='programming'),
    path('life-coaching/', views.life_coaching_expert, name='life_coaching'),
    path('api/chat/', views.api_expert_chat, name='api_chat'),
]
