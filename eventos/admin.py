from django.contrib import admin
from .models import Evento

@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'couple_names', 'date')
    prepopulated_fields = {'slug': ('title',)}
