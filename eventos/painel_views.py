from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import HttpResponse
from eventos.models import Evento
from convidados.models import Convidado
import csv

def casal_login_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    
    if request.method == 'POST':
        pin = request.POST.get('pin', '')
        if evento.check_password(pin):
            request.session[f'evento_painel_{evento.id}'] = True
            return redirect('casal_dashboard_view', slug=slug)
        else:
            messages.error(request, 'Senha incorreta. Tente novamente.')
            
    return render(request, 'eventos/painel_login.html', {'evento': evento})

def casal_logout_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    request.session.pop(f'evento_painel_{evento.id}', None)
    messages.success(request, 'Você saiu do painel com sucesso.')
    return redirect('casal_login_view', slug=slug)

def casal_dashboard_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    
    if not request.session.get(f'evento_painel_{evento.id}'):
        return redirect('casal_login_view', slug=slug)
        
    convidados = Convidado.objects.for_evento(evento)
    
    # Filtro de status
    status_filter = request.GET.get('status', '')
    if status_filter in ['PENDENTE', 'CONFIRMADO', 'RECUSADO']:
        convidados = convidados.filter(status=status_filter)
        
    total_confirmados = Convidado.objects.for_evento(evento).filter(status='CONFIRMADO').count()
    total_recusados = Convidado.objects.for_evento(evento).filter(status='RECUSADO').count()
    total_pendentes = Convidado.objects.for_evento(evento).filter(status='PENDENTE').count()
    total_geral = Convidado.objects.for_evento(evento).count()
    
    return render(request, 'eventos/painel_dashboard.html', {
        'evento': evento,
        'convidados': convidados,
        'total_confirmados': total_confirmados,
        'total_recusados': total_recusados,
        'total_pendentes': total_pendentes,
        'total_geral': total_geral,
        'status_filter': status_filter,
    })

def casal_convidados_csv_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    
    if not request.session.get(f'evento_painel_{evento.id}'):
        return redirect('casal_login_view', slug=slug)
        
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="convidados_{evento.slug}.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Nome', 'E-mail', 'Telefone', 'Status', 'Permite Acompanhante', 'Nome do Acompanhante'])
    
    for c in Convidado.objects.for_evento(evento):
        writer.writerow([c.name, c.email or '', c.phone or '', c.get_status_display(), 'Sim' if c.plus_one_allowed else 'Não', c.plus_one_name or ''])
        
    return response
