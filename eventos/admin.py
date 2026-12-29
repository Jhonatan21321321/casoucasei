from django import forms
from django.contrib import admin
from django.contrib.auth.hashers import make_password
from django.utils.html import format_html
from .models import Evento, CasouCaseiFotoGaleria, CasouCaseiMensagem, CasouCaseiPresente, CasouCaseiContribuicaoPresente, CatalogoPresente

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
    list_display = ('title', 'slug', 'couple_names', 'couple_email', 'date', 'time')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [CasouCaseiFotoGaleriaInline, CasouCaseiMensagemInline, CasouCaseiPresenteInline]
    search_fields = ('title', 'couple_names', 'slug', 'couple_email', 'couple_emails')
    fields = ('title', 'slug', 'couple_names', 'couple_email', 'couple_emails', 'senha_painel', 'pix_key', 'pix_key_type', 'date', 'time', 'location_name', 'location_address', 'google_maps_url', 'story', 'cover_image')

@admin.register(CatalogoPresente)
class CatalogoPresenteAdmin(admin.ModelAdmin):
    list_display = ('image_thumbnail', 'name', 'category', 'suggested_price', 'is_active', 'order')
    list_filter = ('is_active', 'category')
    search_fields = ('name', 'category', 'description')
    list_editable = ('is_active', 'order')
    fields = ('name', 'category', 'suggested_price', 'image', 'imagem_url', 'largura', 'altura', 'is_active', 'order', 'image_preview')
    readonly_fields = ('image_preview',)

    def image_thumbnail(self, obj):
        img_url = None
        if obj.image and hasattr(obj.image, 'url'):
            img_url = obj.image.url
        elif obj.imagem_url:
            img_url = obj.imagem_url

        if not img_url:
            return "—"

        return format_html(
            '<img src="{}" alt="" loading="lazy" style="width: 48px; height: 48px; object-fit: contain; background: white; border-radius: 6px; display: block;" />',
            img_url
        )
    image_thumbnail.short_description = "Foto"

    def image_preview(self, obj):
        return format_html('<div style="max-width: 150px; max-height: 150px;">{}</div>', obj.render_img_tag)
    image_preview.short_description = "Prévia da Imagem"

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
    list_display = ('name', 'price', 'evento', 'catalogo_item')
    list_filter = ('evento', 'catalogo_item')
    search_fields = ('name',)

@admin.register(CasouCaseiContribuicaoPresente)
class CasouCaseiContribuicaoPresenteAdmin(admin.ModelAdmin):
    list_display = ('contributor_name', 'presente', 'status', 'created_at')
    list_filter = ('status', 'presente__evento')
    search_fields = ('contributor_name', 'message')

from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from allauth.socialaccount.models import SocialAccount
from allauth.socialaccount.admin import SocialAccountAdmin

try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'is_staff')
    search_fields = ('email', 'first_name', 'last_name')

try:
    admin.site.unregister(SocialAccount)
except admin.sites.NotRegistered:
    pass

@admin.register(SocialAccount)
class CustomSocialAccountAdmin(SocialAccountAdmin):
    list_display = ('get_user_email', 'provider', 'uid', 'date_joined')
    search_fields = ('user__email', 'provider', 'uid')

    def get_user_email(self, obj):
        return obj.user.email
    get_user_email.short_description = 'E-mail do Usuário'
