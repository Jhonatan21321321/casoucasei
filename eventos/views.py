from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.utils import timezone
from .models import Evento, CasouCaseiMensagem

def evento_publico_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    galeria = evento.fotos_galeria.all()
    mensagens_aprovadas = CasouCaseiMensagem.objects.for_evento(evento).filter(status='APROVADO').order_by('-created_at')

    if request.method == 'POST':
        # Proteção anti-spam (Honeypot simples: campo oculto website deve estar vazio)
        honeypot = request.POST.get('website', '')
        if honeypot:
            # Spam detectado, fingir sucesso mas não salvar
            messages.success(request, 'Sua mensagem foi enviada com sucesso e aguarda aprovação.')
            return redirect('evento_publico_view', slug=slug)

        author_name = request.POST.get('author_name', '').strip()
        message_text = request.POST.get('message', '').strip()

        if not author_name or not message_text:
            messages.error(request, 'Preencha o seu nome e a mensagem.')
        elif len(message_text) > 500:
            messages.error(request, 'A mensagem deve ter no máximo 500 caracteres.')
        else:
            CasouCaseiMensagem.objects.create(
                evento=evento,
                author_name=author_name,
                message=message_text,
                status='PENDENTE'
            )
            messages.success(request, 'Mensagem enviada com sucesso! Ela aparecerá no mural após aprovação dos noivos.')
            
        return redirect('evento_publico_view', slug=slug)

    return render(request, 'eventos/site_casal.html', {
        'evento': evento,
        'galeria': galeria,
        'mensagens': mensagens_aprovadas,
    })
