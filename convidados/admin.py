from django.contrib import admin
from .models import Convidado

@admin.register(Convidado)
class ConvidadoAdmin(admin.ModelAdmin):
    list_display = ('name', 'evento', 'status', 'email', 'phone')
    list_filter = ('status', 'evento')
    search_fields = ('name', 'email', 'phone')
    readonly_fields = ('token',)
