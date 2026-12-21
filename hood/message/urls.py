from django.urls import path
from .views import messageDef

urlpatterns = [
    path('', messageDef , name='message')
]