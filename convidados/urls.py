from django.urls import path
from .views import rsvp_view

urlpatterns = [
    path('convite/<uuid:token>/', rsvp_view, name='rsvp_view'),
]
