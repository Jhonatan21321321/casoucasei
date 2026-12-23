from django.shortcuts import render

def homepage_view(request):
    # Tenta pegar o último evento cadastrado ou um evento de exemplo
    from eventos.models import Evento
    try:
        evento = Evento.objects.latest('created_at')
    except Evento.DoesNotExist:
        evento = None
    
    return render(request, 'homepage.html', {'evento': evento})
