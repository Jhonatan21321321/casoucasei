from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.contrib.sessions.models import Session
from django.utils import timezone
from django.contrib.auth import logout
from eventos.models import Evento, ConfigEvento, ColaboradorEvento
from .painel_views import check_evento_auth, get_panel_context
import html

def casal_configuracoes_hub_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    config, _ = ConfigEvento.objects.get_or_create(evento=evento)

    ctx = get_panel_context(evento, request, 'configuracoes')
    ctx.update({'config': config})
    return render(request, 'eventos/configuracoes.html', ctx)

def casal_configuracoes_sub_view(request, slug, secao):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    config, _ = ConfigEvento.objects.get_or_create(evento=evento)

    if request.method == 'POST':
        action = request.POST.get('action')
        
        # 1. Geral toggles (HTMX auto save ou submit)
        if secao == 'geral':
            config.selo_casados = bool(request.POST.get('selo_casados'))
            config.contagem_regressiva = bool(request.POST.get('contagem_regressiva'))
            config.contador_visitas = bool(request.POST.get('contador_visitas'))
            config.social_menu = bool(request.POST.get('social_menu'))
            config.social_footer = bool(request.POST.get('social_footer'))
            config.botao_whatsapp = bool(request.POST.get('botao_whatsapp'))
            config.save()
            messages.success(request, 'Configurações gerais atualizadas!')

        elif secao == 'conteudo':
            config.permitir_publicacoes = bool(request.POST.get('permitir_publicacoes'))
            config.moderacao_mensagens = bool(request.POST.get('moderacao_mensagens'))
            config.save()
            messages.success(request, 'Configurações de conteúdo atualizadas!')

        elif secao == 'notificacoes':
            config.notif_rsvp = bool(request.POST.get('notif_rsvp'))
            config.notif_mensagem = bool(request.POST.get('notif_mensagem'))
            config.notif_presente = bool(request.POST.get('notif_presente'))
            config.notif_resumo = bool(request.POST.get('notif_resumo'))
            config.save()
            messages.success(request, 'Preferências de notificações atualizadas!')

        elif secao == 'presentes':
            config.presentes_exibicao = request.POST.get('presentes_exibicao', 'grade')
            config.presentes_ordenacao = bool(request.POST.get('presentes_ordenacao'))
            config.presentes_filtros_categoria = bool(request.POST.get('presentes_filtros_categoria'))
            config.presentes_filtros_preco = bool(request.POST.get('presentes_filtros_preco'))
            config.presentes_comprados_status = request.POST.get('presentes_comprados_status', 'manter_comprado')
            config.presentes_cartao_mensagem = bool(request.POST.get('presentes_cartao_mensagem'))
            config.save()
            messages.success(request, 'Configurações da lista de presentes atualizadas!')

        elif secao == 'mensagens':
            msg_agradecimento = request.POST.get('mensagem_agradecimento', '').strip()
            if len(msg_agradecimento) <= 500:
                config.mensagem_agradecimento = msg_agradecimento
                config.save()
                messages.success(request, 'Mensagem de agradecimento atualizada!')
            else:
                messages.error(request, 'A mensagem deve ter no máximo 500 caracteres.')

        elif secao == 'contas':
            # Verificar se usuário é criador
            user_email = request.user.email if request.user.is_authenticated else ''
            if not evento.is_creator(user_email):
                from django.http import HttpResponseForbidden
                return HttpResponseForbidden("Somente o criador do site pode adicionar ou remover contas.")
            
            action_conta = request.POST.get('action_conta', '')
            if action_conta == 'vincular':
                novo_email = request.POST.get('email', '').strip().lower()
                if not novo_email or '@' not in novo_email:
                    messages.error(request, 'E-mail inválido.')
                elif evento.colaboradores.count() >= 3:
                    messages.error(request, 'Limite máximo de 3 contas extras atingido.')
                elif Evento.objects.filter(couple_email__iexact=novo_email).exists() or ColaboradorEvento.objects.filter(email__iexact=novo_email).exclude(evento=evento).exists():
                    messages.error(request, 'Este e-mail já possui um evento cadastrado ou está vinculado a outro casamento (uma conta Google = um evento).')
                elif evento.colaboradores.filter(email__iexact=novo_email).exists():
                    messages.error(request, 'Este e-mail já está vinculado.')
                else:
                    ColaboradorEvento.objects.create(evento=evento, email=novo_email, created_by=request.user if request.user.is_authenticated else None)
                    messages.success(request, 'Conta vinculada com sucesso!')
            elif action_conta == 'remover':
                colab_id = request.POST.get('colab_id')
                colab = get_object_or_404(ColaboradorEvento, id=colab_id, evento=evento)
                # Impedir remover o próprio criador
                if evento.is_creator(colab.email):
                    messages.error(request, 'Não é possível remover o criador do site.')
                else:
                    colab_email = colab.email
                    colab.delete()
                    # Encerrar sessões ativas daquele e-mail se possível ou limpar session
                    messages.success(request, 'Conta removida com sucesso.')

        elif secao == 'privacidade':
            config.aparecer_buscas = bool(request.POST.get('aparecer_buscas'))
            privado = bool(request.POST.get('evento_privado'))
            senha_privada = request.POST.get('senha_privada', '').strip()
            config.evento_privado = privado
            if senha_privada:
                config.set_senha_privada(senha_privada)
            elif not privado:
                config.senha_privada_hash = None
            config.save()
            messages.success(request, 'Configurações de privacidade atualizadas!')

        elif secao == 'seguranca':
            if action == 'excluir_evento':
                user_email = request.user.email if request.user.is_authenticated else ''
                if not evento.is_creator(user_email):
                    from django.http import HttpResponseForbidden
                    return HttpResponseForbidden("Somente o criador do site pode excluir o evento.")
                conf_slug = request.POST.get('confirm_slug', '').strip()
                if conf_slug == evento.slug:
                    evento.delete()
                    messages.success(request, 'Evento excluído com sucesso.')
                    return redirect('criar_casamento')
                else:
                    messages.error(request, 'O slug digitado não confere. Confirmação cancelada.')

        elif secao == 'dispositivos':
            session_key = request.POST.get('session_key')
            if session_key:
                try:
                    s = Session.objects.get(pk=session_key)
                    s.delete()
                    messages.success(request, 'Sessão encerrada com sucesso.')
                except Session.DoesNotExist:
                    pass

        return redirect('casal_configuracoes_sub_view', slug=slug, secao=secao)

    # Obter sessões ativas do usuário logado (se houver user)
    active_sessions = []
    if request.user.is_authenticated:
        now = timezone.now()
        all_sessions = Session.objects.filter(expire_date__gte=now)
        for s in all_sessions:
            data = s.get_decoded()
            if data.get('_auth_user_id') == str(request.user.id):
                ua = request.META.get('HTTP_USER_AGENT', '')
                browser = "Navegador Web"
                if "Mobile" in ua:
                    browser = "Celular / Mobile"
                elif "Chrome" in ua:
                    browser = "Google Chrome"
                elif "Safari" in ua:
                    browser = "Apple Safari"
                elif "Firefox" in ua:
                    browser = "Mozilla Firefox"
                
                active_sessions.append({
                    'session_key': s.session_key,
                    'browser': browser,
                    'expire_date': s.expire_date,
                    'is_current': (s.session_key == request.session.session_key)
                })

    user_email = request.user.email if request.user.is_authenticated else ''
    is_creator_val = evento.is_creator(user_email)
    colaboradores_list = evento.colaboradores.all().order_by('created_at')

    ctx = get_panel_context(evento, request, 'configuracoes')
    ctx.update({
        'config': config,
        'secao': secao,
        'active_sessions': active_sessions,
        'is_creator': is_creator_val,
        'colaboradores': colaboradores_list,
        'creator_email': evento.couple_email,
    })

    template_map = {
        'geral': 'eventos/config_geral.html',
        'conteudo': 'eventos/config_conteudo.html',
        'notificacoes': 'eventos/config_notificacoes.html',
        'presentes': 'eventos/config_presentes.html',
        'mensagens': 'eventos/config_mensagens.html',
        'contas': 'eventos/config_contas.html',
        'privacidade': 'eventos/config_privacidade.html',
        'seguranca': 'eventos/config_seguranca.html',
        'dispositivos': 'eventos/config_dispositivos.html',
        'cookies': 'eventos/config_cookies.html',
        'sobre': 'eventos/config_sobre.html',
    }

    t_name = template_map.get(secao, 'eventos/configuracoes.html')
    return render(request, t_name, ctx)
