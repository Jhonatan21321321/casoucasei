from django.shortcuts import get_object_or_404, render
from .models import Evento

def evento_publico_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    galeria = evento.fotos_galeria.all()
    
    return render(request, 'eventos/site_casal.html', {
        'evento': evento,
        'galeria': galeria,
    })
