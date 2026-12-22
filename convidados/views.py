from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from .models import Convidado

def rsvp_view(request, token):
    convidado = get_object_or_404(Convidado, token=token)
    evento = convidado.evento

    if request.method == 'POST':
        status = request.POST.get('status')
        plus_one_name = request.POST.get('plus_one_name', '').strip()

        if status in ['CONFIRMADO', 'RECUSADO']:
            convidado.status = status
            if convidado.plus_one_allowed:
                convidado.plus_one_name = plus_one_name
            convidado.save()
            messages.success(request, 'Sua resposta foi enviada com sucesso! Obrigado.')
        else:
            messages.error(request, 'Status inválido.')

        return redirect('rsvp_view', token=token)

    return render(request, 'convidados/rsvp.html', {
        'convidado': convidado,
        'evento': evento,
    })
