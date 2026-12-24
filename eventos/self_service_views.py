from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.utils.text import slugify
from eventos.models import Evento
from datetime import date

@login_required
def selecionar_casamento_view(request):
    email = request.user.email
    eventos = [ev for ev in Evento.objects.all() if ev.is_email_authorized(email)]
    
    if len(eventos) == 1:
        return redirect('casal_dashboard_view', slug=eventos[0].slug)
    elif len(eventos) == 0:
        return redirect('criar_casamento')

    return render(request, 'eventos/selecionar_casamento.html', {'eventos': eventos, 'email': email})

@login_required
def criar_casamento_view(request):
    email = request.user.email
    
    if request.method == 'POST':
        couple_names = request.POST.get('couple_names', '').strip()
        title = request.POST.get('title', '').strip() or f"Casamento de {couple_names}"
        slug_input = request.POST.get('slug', '').strip()
        wedding_date = request.POST.get('date', '').strip() or str(date.today())

        slug = slugify(slug_input or couple_names)
        
        if not couple_names or not slug:
            messages.error(request, 'Preencha o nome dos noivos e o link (slug).')
        elif Evento.objects.filter(slug=slug).exists():
            messages.error(request, 'Este link (slug) já está em uso. Escolha outro.')
        else:
            evento = Evento.objects.create(
                title=title,
                slug=slug,
                couple_names=couple_names,
                couple_email=email,
                date=wedding_date
            )
            request.session[f'evento_painel_{evento.id}'] = True
            messages.success(request, 'Casamento criado com sucesso! Bem-vindo ao seu painel.')
            return redirect('casal_dashboard_view', slug=evento.slug)

    return render(request, 'eventos/criar_casamento.html', {'email': email})

def universal_logout_view(request):
    # Limpar sessões de painel de todos os eventos e deslogar user do Django
    keys_to_delete = [k for k in request.session.keys() if k.startswith('evento_painel_')]
    for k in keys_to_delete:
        del request.session[k]
    logout(request)
    messages.success(request, 'Você saiu da sua conta com sucesso.')
    return redirect('homepage')
