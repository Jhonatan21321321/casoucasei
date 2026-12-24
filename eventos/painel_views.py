from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import HttpResponse
from eventos.models import Evento, CasouCaseiMensagem, CasouCaseiContribuicaoPresente
from convidados.models import Convidado
import csv

def casal_login_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    
    unauthorized_email = request.session.pop('unauthorized_google_email', None)
    if unauthorized_email:
        return render(request, 'eventos/nao_vinculado.html', {'email': unauthorized_email, 'evento': evento})

    if request.user.is_authenticated and request.user.email:
        if evento.is_email_authorized(request.user.email):
            request.session[f'evento_painel_{evento.id}'] = True
            return redirect('casal_dashboard_view', slug=slug)
        elif request.method == 'GET' and not request.session.get(f'evento_painel_{evento.id}'):
            messages.warning(request, f'A conta Google ({request.user.email}) não está vinculada a este casamento. Entre com a conta correta ou utilize a senha do painel.')

    if request.method == 'POST':
        pin = request.POST.get('pin', '')
        if evento.check_password(pin):
            request.session[f'evento_painel_{evento.id}'] = True
            return redirect('casal_dashboard_view', slug=slug)
        else:
            messages.error(request, 'Senha incorreta. Tente novamente.')
            
    return render(request, 'eventos/painel_login.html', {'evento': evento})

def nao_vinculado_geral_view(request):
    email = request.session.pop('unauthorized_google_email', request.GET.get('email', ''))
    return render(request, 'eventos/nao_vinculado.html', {'email': email})

def accounts_login_redirect_view(request):
    # Redirecionar /accounts/login/ genérico para a raiz ou primeira página de login de evento
    evento = Evento.objects.first()
    if evento:
        return redirect('casal_login_view', slug=evento.slug)
    return redirect('homepage')

def accounts_signup_redirect_view(request):
    return redirect('homepage')

def casal_logout_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    request.session.pop(f'evento_painel_{evento.id}', None)
    messages.success(request, 'Você saiu do painel com sucesso.')
    return redirect('casal_login_view', slug=slug)

def casal_dashboard_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    
    authorized = request.session.get(f'evento_painel_{evento.id}')
    if not authorized and request.user.is_authenticated and request.user.email:
        if evento.is_email_authorized(request.user.email):
            authorized = True
            request.session[f'evento_painel_{evento.id}'] = True

    if not authorized:
        messages.error(request, 'Acesso não autorizado. Por favor, faça login com a conta Google correta ou utilize a senha do evento.')
        return redirect('casal_login_view', slug=slug)
        
    convidados = Convidado.objects.for_evento(evento)
    mensagens = CasouCaseiMensagem.objects.for_evento(evento).order_by('-created_at')
    contribuicoes = CasouCaseiContribuicaoPresente.objects.for_evento(evento).order_by('-created_at')
    
    if request.method == 'POST':
        pix_key = request.POST.get('pix_key', '').strip()
        pix_key_type = request.POST.get('pix_key_type', '').strip()
        evento.pix_key = pix_key
        evento.pix_key_type = pix_key_type
        evento.save()
        messages.success(request, 'Chave Pix atualizada com sucesso!')
        return redirect('casal_dashboard_view', slug=slug)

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
        'mensagens': mensagens,
        'contribuicoes': contribuicoes,
        'total_confirmados': total_confirmados,
        'total_recusados': total_recusados,
        'total_pendentes': total_pendentes,
        'total_geral': total_geral,
        'status_filter': status_filter,
    })

def casal_mensagem_acao_view(request, slug, msg_id):
    evento = get_object_or_404(Evento, slug=slug)
    
    if not request.session.get(f'evento_painel_{evento.id}'):
        return redirect('casal_login_view', slug=slug)
        
    mensagem = get_object_or_404(CasouCaseiMensagem, id=msg_id, evento=evento)
    acao = request.POST.get('acao')
    
    if acao == 'aprovar':
        mensagem.status = 'APROVADO'
        mensagem.save()
        messages.success(request, 'Mensagem aprovada com sucesso!')
    elif acao == 'remover':
        mensagem.delete()
        messages.success(request, 'Mensagem removida com sucesso!')
        
    return redirect('casal_dashboard_view', slug=slug)

def casal_contribuicao_acao_view(request, slug, contrib_id):
    evento = get_object_or_404(Evento, slug=slug)
    
    if not request.session.get(f'evento_painel_{evento.id}'):
        return redirect('casal_login_view', slug=slug)
        
    contrib = get_object_or_404(CasouCaseiContribuicaoPresente, id=contrib_id, presente__evento=evento)
    acao = request.POST.get('acao')
    
    if acao == 'confirmar':
        contrib.status = 'CONFIRMADO'
        contrib.save()
        messages.success(request, 'Recebimento do presente confirmado com sucesso!')
    elif acao == 'remover':
        contrib.delete()
        messages.success(request, 'Contribuição removida com sucesso!')
        
    return redirect('casal_dashboard_view', slug=slug)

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
