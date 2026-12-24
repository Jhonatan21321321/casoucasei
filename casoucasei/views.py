from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.http import HttpResponse
from eventos.models import Evento
from datetime import date

def homepage_view(request):
    user_eventos = []
    if request.user.is_authenticated and request.user.email:
        email = request.user.email
        user_eventos = [ev for ev in Evento.objects.all() if ev.is_email_authorized(email)]
    
    single_evento = user_eventos[0] if len(user_eventos) == 1 else None
    
    return render(request, 'homepage.html', {
        'user_eventos': user_eventos,
        'single_evento': single_evento,
        'request': request,
    })

@login_required
def universal_logout_view(request):
    # Limpar sessões de painel de todos os eventos
    keys_to_delete = [k for k in request.session.keys() if k.startswith('evento_painel_')]
    for k in keys_to_delete:
        del request.session[k]
    logout(request)
    messages.success(request, 'Você saiu da sua conta com sucesso.')
    return redirect('homepage')
