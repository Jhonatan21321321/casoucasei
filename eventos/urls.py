from django.urls import path
from .views import evento_publico_view

urlpatterns = [
    path('<slug:slug>/', evento_publico_view, name='evento_publico_view'),
]
