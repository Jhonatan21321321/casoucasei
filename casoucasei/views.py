from django.shortcuts import render
from eventos.models import Evento

def homepage_view(request):
    user_eventos = []
    if request.user.is_authenticated and request.user.email:
        email = request.user.email
        user_eventos = [ev for ev in Evento.objects.all() if ev.is_email_authorized(email)]
    
    return render(request, 'homepage.html', {
        'user_eventos': user_eventos,
        'single_evento': user_eventos[0] if len(user_eventos) == 1 else None,
    })
