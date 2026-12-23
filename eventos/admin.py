from django.contrib import admin
from .models import Evento, CasouCaseiFotoGaleria, CasouCaseiMensagem, CasouCaseiPresente, CasouCaseiContribuicaoPresente

class CasouCaseiFotoGaleriaInline(admin.TabularInline):
    model = CasouCaseiFotoGaleria
    extra = 1

class CasouCaseiMensagemInline(admin.TabularInline):
    model = CasouCaseiMensagem
    extra = 0

class CasouCaseiPresenteInline(admin.TabularInline):
    model = CasouCaseiPresente
    extra = 0

@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'couple_names', 'date', 'time')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [CasouCaseiFotoGaleriaInline, CasouCaseiMensagemInline, CasouCaseiPresenteInline]
    search_fields = ('title', 'couple_names', 'slug')
    fields = ('title', 'slug', 'couple_names', 'couple_pin', 'pix_key', 'pix_key_type', 'date', 'time', 'location_name', 'location_address', 'google_maps_url', 'story', 'cover_image')

@admin.register(CasouCaseiMensagem)
class CasouCaseiMensagemAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'evento', 'status', 'created_at')
    list_filter = ('status', 'evento')
    search_fields = ('author_name', 'message')

@admin.register(CasouCaseiPresente)
class CasouCaseiPresenteAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'evento')
    list_filter = ('evento',)
    search_fields = ('name',)

@admin.register(CasouCaseiContribuicaoPresente)
class CasouCaseiContribuicaoPresenteAdmin(admin.ModelAdmin):
    list_display = ('contributor_name', 'presente', 'status', 'created_at')
    list_filter = ('status', 'presente__evento')
    search_fields = ('contributor_name', 'message')
