from django.urls import path
from .views import catalogHome

urlpatterns = [
    path('', catalogHome , name='catalog')
]