from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import HttpResponse
from eventos.models import Evento, ConfigRSVP, RespostaRSVP, Pagina
from convidados.models import Convidado
from .painel_views import check_evento_auth, get_panel_context
import csv

def casal_rsvp_hub_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    config, _ = ConfigRSVP.objects.get_or_create(
        evento=evento,
        defaults={
            'titulo_evento': evento.title,
            'data_evento': evento.date,
            'horario_evento': evento.time,
        }
    )
    if not config.titulo_evento:
        config.titulo_evento = evento.title
    if not config.data_evento:
        config.data_evento = evento.date
    if not config.horario_evento:
        config.horario_evento = evento.time

    paginas = Pagina.objects.for_evento(evento)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'criar_rsvp':
            tipo = request.POST.get('tipo', 'aberta')
            titulo = request.POST.get('titulo_evento', '').strip() or evento.title
            data_str = request.POST.get('data_evento', '')
            horario_str = request.POST.get('horario_evento', '')

            config.tipo = tipo
            config.titulo_evento = titulo
            if data_str:
                from datetime import datetime
                try:
                    config.data_evento = datetime.strptime(data_str, '%Y-%m-%d').date()
                except ValueError:
                    config.data_evento = evento.date
            else:
                config.data_evento = evento.date

            if horario_str:
                from datetime import datetime
                try:
                    config.horario_evento = datetime.strptime(horario_str, '%H:%M').time()
                except ValueError:
                    config.horario_evento = evento.time
            else:
                config.horario_evento = evento.time

            config.save()
            messages.success(request, 'Lista de confirmação criada/atualizada com sucesso!')
            return redirect('casal_rsvp_hub_view', slug=slug)
        elif action == 'editar_detalhes':
            titulo = request.POST.get('titulo_evento', '').strip() or evento.title
            data_str = request.POST.get('data_evento', '')
            horario_str = request.POST.get('horario_evento', '')
            config.titulo_evento = titulo
            if data_str:
                from datetime import datetime
                try:
                    config.data_evento = datetime.strptime(data_str, '%Y-%m-%d').date()
                except ValueError:
                    pass
            if horario_str:
                from datetime import datetime
                try:
                    config.horario_evento = datetime.strptime(horario_str, '%H:%M').time()
                except ValueError:
                    pass
            config.save()
            messages.success(request, 'Detalhes do evento atualizados!')
            return redirect('casal_rsvp_hub_view', slug=slug)
        elif action == 'vincular_pagina':
            pagina_ids = request.POST.getlist('pagina_ids')
            if hasattr(config, 'paginas_vinculadas'):
                config.paginas_vinculadas.set(pagina_ids)
            messages.success(request, 'Páginas do site atualizadas com o bloco RSVP!')
            return redirect('casal_rsvp_hub_view', slug=slug)
        elif action == 'remover_rsvp':
            config.delete()
            RespostaRSVP.objects.filter(evento=evento).delete()
            messages.success(request, 'Lista de confirmação removida.')
            return redirect('casal_rsvp_hub_view', slug=slug)

    respostas = RespostaRSVP.objects.filter(evento=evento)
    total_confirmados = respostas.filter(status='CONFIRMADO').count()
    total_pessoas = sum(r.num_acompanhantes + 1 for r in respostas.filter(status='CONFIRMADO'))

    ctx = get_panel_context(evento, request, 'convidados')
    ctx.update({
        'config': config,
        'paginas': paginas,
        'respostas': respostas,
        'total_confirmados': total_confirmados,
        'total_pessoas': total_pessoas,
    })
    return render(request, 'eventos/rsvp_hub.html', ctx)

def casal_rsvp_gerenciar_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    config, _ = ConfigRSVP.objects.get_or_create(
        evento=evento,
        defaults={
            'titulo_evento': evento.title,
            'data_evento': evento.date,
            'horario_evento': evento.time,
        }
    )
    if not config.titulo_evento:
        config.titulo_evento = evento.title
    if not config.data_evento:
        config.data_evento = evento.date
    if not config.horario_evento:
        config.horario_evento = evento.time

    respostas = RespostaRSVP.objects.filter(evento=evento)
    convidados = Convidado.objects.for_evento(evento)

    active_tab = request.GET.get('tab', 'convidados')

    status_filter = request.GET.get('status', '')
    if status_filter in ['PENDENTE', 'CONFIRMADO', 'RECUSADO']:
        respostas = respostas.filter(status=status_filter)

    busca = request.GET.get('busca', '').strip()
    if busca:
        convidados = convidados.filter(name__icontains=busca)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'adicionar_convidado':
            nome = request.POST.get('name', '').strip()
            email = request.POST.get('email', '').strip()
            phone = request.POST.get('phone', '').strip()
            plus_one = bool(request.POST.get('plus_one_allowed'))
            if nome:
                Convidado.objects.create(evento=evento, name=nome, email=email or None, phone=phone or None, plus_one_allowed=plus_one)
                messages.success(request, 'Convidado adicionado com sucesso!')
            return redirect(f"{request.path}?tab=convidados")
        elif action == 'importar_massa':
            nomes_raw = request.POST.get('nomes_massa', '')
            linhas = nomes_raw.splitlines()
            count = 0
            for l in linhas:
                nome = l.strip()
                if nome:
                    Convidado.objects.create(evento=evento, name=nome)
                    count += 1
            messages.success(request, f"{count} convidados importados com sucesso!")
            return redirect(f"{request.path}?tab=convidados")
        elif action == 'remover_convidado':
            c_id = request.POST.get('convidado_id')
            Convidado.objects.filter(id=c_id, evento=evento).delete()
            messages.success(request, 'Convidado removido.')
            return redirect(f"{request.path}?tab=convidados")
        elif action == 'toggle_tipo':
            config.tipo = 'reservada' if config.tipo == 'aberta' else 'aberta'
            config.save()
            messages.success(request, f"Modo da lista alterado para: {config.get_tipo_display()}")
            return redirect(f"{request.path}?tab=configuracoes")
        elif action == 'salvar_config':
            config.pedir_nome_acompanhantes = bool(request.POST.get('pedir_nome_acompanhantes'))
            config.faixa_etaria_ativo = bool(request.POST.get('faixa_etaria_ativo'))
            config.divulgar_lista_presentes = bool(request.POST.get('divulgar_lista_presentes'))
            config.notificar_casal_email = bool(request.POST.get('notificar_casal_email'))
            config.save()
            messages.success(request, 'Configurações de RSVP atualizadas!')
            return redirect(f"{request.path}?tab=configuracoes")

    total_confirmados = convidados.filter(status='CONFIRMADO').count()
    total_pessoas = sum(1 for c in convidados if c.status == 'CONFIRMADO')

    ctx = get_panel_context(evento, request, 'convidados')
    ctx.update({
        'config': config,
        'respostas': respostas,
        'convidados': convidados,
        'active_tab': active_tab,
        'status_filter': status_filter,
        'busca': busca,
        'total_confirmados': total_confirmados,
        'total_pessoas': total_pessoas,
    })
    return render(request, 'eventos/rsvp_gerenciar.html', ctx)

def casal_rsvp_export_csv(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="respostas_rsvp_{evento.slug}.csv"'

    writer = csv.writer(response)
    writer.writerow(['Nome', 'Status', 'Acompanhantes', 'Mensagem', 'Data'])

    for c in Convidado.objects.for_evento(evento):
        writer.writerow([c.name, c.status, 0, '', c.updated_at.strftime('%d/%m/%Y %H:%M')])

    return response
