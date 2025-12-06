from django.urls import path
from . import views

app_name = 'recordings'

urlpatterns = [
    path('upload/', views.upload_audio, name='upload_audio'),
    path('', views.audio_list, name='audio_list'),
    path('delete/<int:pk>/', views.delete_recording, name='delete_recording'),
]
