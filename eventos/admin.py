from django.contrib import admin
from .models import Evento, CasouCaseiFotoGaleria

class CasouCaseiFotoGaleriaInline(admin.TabularInline):
    model = CasouCaseiFotoGaleria
    extra = 1

@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'couple_names', 'date', 'time')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [CasouCaseiFotoGaleriaInline]
    search_fields = ('title', 'couple_names', 'slug')
