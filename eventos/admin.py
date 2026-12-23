from django import forms
from django.contrib import admin
from django.contrib.auth.hashers import make_password
from .models import Evento, CasouCaseiFotoGaleria, CasouCaseiMensagem, CasouCaseiPresente, CasouCaseiContribuicaoPresente

class EventoAdminForm(forms.ModelForm):
    senha_painel = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Deixe em branco para manter a atual'}),
        label="Senha do Painel (Nova)"
    )

    class Meta:
        model = Evento
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Se já existe instância, não exibimos o hash, mas deixamos claro que há senha configurada se couple_pin estiver preenchido
        if self.instance and self.instance.pk and self.instance.couple_pin:
            self.fields['senha_painel'].help_text = "Senha configurada (preencha apenas se desejar alterá-la)."

    def save(self, commit=True):
        evento = super().save(commit=False)
        senha = self.cleaned_data.get('senha_painel')
        if senha:
            evento.couple_pin = make_password(senha)
        if commit:
            evento.save()
        return evento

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
    form = EventoAdminForm
    list_display = ('title', 'slug', 'couple_names', 'date', 'time')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [CasouCaseiFotoGaleriaInline, CasouCaseiMensagemInline, CasouCaseiPresenteInline]
    search_fields = ('title', 'couple_names', 'slug')
    fields = ('title', 'slug', 'couple_names', 'senha_painel', 'pix_key', 'pix_key_type', 'date', 'time', 'location_name', 'location_address', 'google_maps_url', 'story', 'cover_image')

@admin.register(CasouCaseiMensagem)
class CasouCaseiMensagemAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'evento', 'status', 'created_at')
    list_filter = ('status', 'evento')
    search_fields = ('author_name', 'message')
    actions = ['aprovar_mensagens']

    @admin.action(description="Aprovar mensagens selecionadas")
    def aprovar_mensagens(self, request, queryset):
        updated = queryset.update(status='APROVADO')
        self.message_user(request, f"{updated} mensagem(ns) aprovada(s) com sucesso.")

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
