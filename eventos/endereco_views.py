import re
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import Http404, JsonResponse
from eventos.models import Evento, SlugAntigo
from .painel_views import check_evento_auth, get_panel_context

RESERVED_SLUGS = [
    'admin', 'painel', 'accounts', 'convite', 'media', 'static', 'healthz',
    'api', 'login', 'entrar', 'www', 'sair', 'logout', 'signup', 'register',
    'contato', 'sobre', 'termos', 'privacidade'
]

def validar_slug_personalizado(novo_slug, evento_atual):
    novo_slug = novo_slug.strip().lower()
    
    if len(novo_slug) < 3 or len(novo_slug) > 40:
        return False, "O endereço deve ter entre 3 e 40 caracteres."
    
    if not re.match(r'^[a-z]', novo_slug):
        return False, "O endereço deve começar com uma letra."
    
    if not re.match(r'^[a-z0-9\-]+$', novo_slug):
        return False, "Use apenas letras minúsculas, números e hífen."
    
    if novo_slug in RESERVED_SLUGS:
        return False, "Este endereço é uma palavra reservada do sistema."
    
    # Checar se já existe em Evento (exceto o próprio)
    if Evento.objects.filter(slug=novo_slug).exclude(id=evento_atual.id).exists():
        return False, "Este endereço já está em uso por outro casamento."
    
    # Checar se já existe em SlugAntigo
    if SlugAntigo.objects.filter(slug=novo_slug).exists():
        return False, "Este endereço já foi utilizado ou está reservado."
    
    return True, "Endereço disponível!"

def casal_endereco_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    disponivel_msg = None
    erro_msg = None
    novo_pretendido = ""

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'verificar':
            novo_pretendido = request.POST.get('novo_slug', '').strip().lower()
            valido, msg = validar_slug_personalizado(novo_pretendido, evento)
            if valido:
                disponivel_msg = msg
            else:
                erro_msg = msg
        elif action == 'alterar':
            if evento.trocas_endereco_count >= 3:
                messages.error(request, 'Você já atingiu o limite máximo de 3 trocas de endereço.')
                return redirect('casal_endereco_view', slug=slug)

            novo_pretendido = request.POST.get('novo_slug', '').strip().lower()
            valido, msg = validar_slug_personalizado(novo_pretendido, evento)
            if not valido:
                messages.error(request, msg)
                return redirect('casal_endereco_view', slug=slug)

            # Salvar o slug antigo na tabela SlugAntigo para redirecionamento permanente (301) e reserva eterna
            SlugAntigo.objects.get_or_create(evento=evento, slug=evento.slug)

            # Atualizar slug do Evento
            evento.slug = novo_pretendido
            evento.trocas_endereco_count += 1
            evento.save()

            messages.success(request, f'Endereço alterado com sucesso para casoucasei.casadigitaltech.com.br/{novo_pretendido}!')
            return redirect('casal_endereco_view', slug=novo_pretendido)

    trocas_restantes = max(0, 3 - evento.trocas_endereco_count)
    base_url = f"{request.scheme}://{request.get_host()}"

    ctx = get_panel_context(evento, request, 'site')
    ctx.update({
        'base_url': base_url,
        'trocas_restantes': trocas_restantes,
        'disponivel_msg': disponivel_msg,
        'erro_msg': erro_msg,
        'novo_pretendido': novo_pretendido,
    })
    return render(request, 'eventos/endereco_personalizado.html', ctx)
