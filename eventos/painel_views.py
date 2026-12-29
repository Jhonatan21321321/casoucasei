from decimal import Decimal
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import HttpResponse
from django.views.decorators.clickjacking import xframe_options_sameorigin
from eventos.models import Evento, ColaboradorEvento, CasouCaseiMensagem, CasouCaseiContribuicaoPresente, Pagina, BlocoPagina, UserProfile, ConfigLayout, CasouCaseiPresente, ConfigPresentes, ConfigMensagens, ConviteDigital, CatalogoPresente
from eventos.templates_data import TEMPLATES_CASOUCASEI, get_template_by_slug
from convidados.models import Convidado
from datetime import date
import csv
import html

def check_evento_auth(request, evento):
    authorized = request.session.get(f'evento_painel_{evento.id}')
    if not authorized and request.user.is_authenticated and request.user.email:
        if evento.is_email_authorized(request.user.email):
            authorized = True
            request.session[f'evento_painel_{evento.id}'] = True
    return authorized

def get_panel_context(evento, request, current_page='inicio'):
    dias_restantes = (evento.date - date.today()).days if evento.date else 0
    return {
        'evento': evento,
        'dias_restantes': dias_restantes,
        'current_page': current_page,
    }

def casal_login_view(request, slug):
    list(messages.get_messages(request))
    evento = get_object_or_404(Evento, slug=slug)
    
    unauthorized_email = request.session.pop('unauthorized_google_email', None)
    if unauthorized_email:
        return render(request, 'eventos/nao_vinculado.html', {'email': unauthorized_email, 'evento': evento})

    if request.user.is_authenticated and request.user.email:
        if evento.is_email_authorized(request.user.email):
            request.session[f'evento_painel_{evento.id}'] = True
            return redirect('casal_presentes_view', slug=slug)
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
    return redirect('google_login')

def accounts_signup_redirect_view(request):
    return redirect('google_login')

def casal_logout_view(request, slug):
    list(messages.get_messages(request))
    evento = get_object_or_404(Evento, slug=slug)
    request.session.pop(f'evento_painel_{evento.id}', None)
    return redirect('casal_login_view', slug=slug)

def casal_dashboard_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    
    if not check_evento_auth(request, evento):
        messages.error(request, 'Acesso não autorizado. Por favor, faça login com a conta Google correta ou utilize a senha do evento.')
        return redirect('casal_login_view', slug=slug)
        
    convidados = Convidado.objects.for_evento(evento)
    mensagens = CasouCaseiMensagem.objects.for_evento(evento).order_by('-created_at')
    contribuicoes = CasouCaseiContribuicaoPresente.objects.for_evento(evento).order_by('-created_at')
    
    status_filter = request.GET.get('status', '')
    if status_filter in ['PENDENTE', 'CONFIRMADO', 'RECUSADO']:
        convidados = convidados.filter(status=status_filter)
        
    total_confirmados = Convidado.objects.for_evento(evento).filter(status='CONFIRMADO').count()
    total_recusados = Convidado.objects.for_evento(evento).filter(status='RECUSADO').count()
    total_pendentes = Convidado.objects.for_evento(evento).filter(status='PENDENTE').count()
    total_geral = Convidado.objects.for_evento(evento).count()
    
    ctx = get_panel_context(evento, request, 'inicio')
    ctx.update({
        'convidados': convidados,
        'mensagens': mensagens,
        'contribuicoes': contribuicoes,
        'total_confirmados': total_confirmados,
        'total_recusados': total_recusados,
        'total_pendentes': total_pendentes,
        'total_geral': total_geral,
        'status_filter': status_filter,
    })
    return render(request, 'eventos/painel_dashboard.html', ctx)

def casal_site_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    if request.method == 'POST':
        evento.couple_names = request.POST.get('couple_names', evento.couple_names).strip()
        evento.title = request.POST.get('title', evento.title).strip()
        evento.date = request.POST.get('date', evento.date)
        time_str = request.POST.get('time', '').strip()
        if time_str:
            evento.time = time_str
        else:
            evento.time = None
        evento.location_name = request.POST.get('location_name', '').strip()
        evento.location_address = request.POST.get('location_address', '').strip()
        evento.google_maps_url = request.POST.get('google_maps_url', '').strip()
        evento.story = request.POST.get('story', '').strip()
        if 'cover_image' in request.FILES:
            evento.cover_image = request.FILES['cover_image']
        evento.save()
        messages.success(request, 'Informações do site atualizadas com sucesso!')
        return redirect('casal_site_view', slug=slug)

    ctx = get_panel_context(evento, request, 'site')
    return render(request, 'eventos/site.html', ctx)

def casal_presentes_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    if request.method == 'POST':
        pix_key = request.POST.get('pix_key', '').strip()
        pix_key_type = request.POST.get('pix_key_type', '').strip()
        evento.pix_key = pix_key
        evento.pix_key_type = pix_key_type
        evento.save()
        messages.success(request, 'Chave Pix atualizada com sucesso!')
        return redirect('casal_presentes_view', slug=slug)

    contribuicoes = CasouCaseiContribuicaoPresente.objects.for_evento(evento).order_by('-created_at')
    ctx = get_panel_context(evento, request, 'presentes')
    ctx.update({'contribuicoes': contribuicoes})
    return render(request, 'eventos/presentes.html', ctx)

def casal_convidados_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    convidados = Convidado.objects.for_evento(evento)
    status_filter = request.GET.get('status', '')
    if status_filter in ['PENDENTE', 'CONFIRMADO', 'RECUSADO']:
        convidados = convidados.filter(status=status_filter)

    ctx = get_panel_context(evento, request, 'convidados')
    ctx.update({
        'convidados': convidados,
        'status_filter': status_filter,
    })
    return render(request, 'eventos/convidados.html', ctx)

def casal_mensagem_acao_view(request, slug, msg_id):
    evento = get_object_or_404(Evento, slug=slug)
    
    if not check_evento_auth(request, evento):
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

SEED_CATALOG = [
    {
        'category': 'Cozinha',
        'icon': '🍳',
        'items': [
            {'name': 'Jogo de Panelas Inox', 'price': 350.00, 'description': 'Conjunto completo para o dia a dia.'},
            {'name': 'Aparelho de Jantar 30 Peças', 'price': 280.00, 'description': 'Porcelana elegante para receber amigos.'},
            {'name': 'Faqueiro Inox 24 Peças', 'price': 150.00, 'description': 'Talheres duráveis e sofisticados.'}
        ]
    },
    {
        'category': 'Eletrodomésticos',
        'icon': '⚡',
        'items': [
            {'name': 'Liquidificador Turbo', 'price': 200.00, 'description': 'Alta potência para sucos e vitaminas.'},
            {'name': 'Airfryer Sem Óleo', 'price': 450.00, 'description': 'Cozinha saudável e prática.'},
            {'name': 'Cafeteira Elétrica', 'price': 250.00, 'description': 'Café fresquinho todas as manhãs.'}
        ]
    },
    {
        'category': 'Enxoval',
        'icon': '🛏️',
        'items': [
            {'name': 'Jogo de Cama 400 Fios', 'price': 300.00, 'description': 'Conforto supremo para o casal.'},
            {'name': 'Kit Toalhas de Banho', 'price': 180.00, 'description': 'Maciez e alta absorção.'},
            {'name': 'Edredom Casal Queen', 'price': 250.00, 'description': 'Quentinho e aconchegante.'}
        ]
    },
    {
        'category': 'Casa',
        'icon': '🏡',
        'items': [
            {'name': 'Kit Potes Herméticos', 'price': 120.00, 'description': 'Organização e conservação de alimentos.'},
            {'name': 'Ferro de Passar a Vapor', 'price': 160.00, 'description': 'Roupas lisinhas sem esforço.'},
            {'name': 'Aspirador de Pó Portátil', 'price': 300.00, 'description': 'Praticidade na limpeza rápida.'}
        ]
    },
    {
        'category': 'Lua de mel',
        'icon': '✈️',
        'items': [
            {'name': 'Jantar Romântico na Lua de Mel', 'price': 350.00, 'description': 'Uma noite inesquecível para os noivos.'},
            {'name': 'Passeio de Barco', 'price': 400.00, 'description': 'Aventura e paisagens incríveis.'},
            {'name': 'Cota de Passagens Aéreas', 'price': 250.00, 'description': 'Ajude-nos a voar para o destino dos sonhos.'}
        ]
    },
    {
        'category': 'Dinheiro livre',
        'icon': '🎁',
        'items': [
            {'name': 'Cota Livre de Apoio', 'price': 100.00, 'description': 'Contribuição com valor flexível.'},
            {'name': 'Presente Surpresa dos Noivos', 'price': 150.00, 'description': 'Deixe a escolha por nossa conta!'}
        ]
    }
]

def validate_pix_key(pix_type, key):
    key = key.strip()
    if not key:
        return False, "A chave Pix não pode estar vazia."
    if pix_type == 'CPF':
        digits = ''.join(filter(str.isdigit, key))
        if len(digits) != 11:
            return False, "CPF inválido. Deve conter 11 dígitos."
    elif pix_type == 'EMAIL':
        if '@' not in key or '.' not in key:
            return False, "E-mail inválido."
    elif pix_type == 'PHONE':
        digits = ''.join(filter(str.isdigit, key))
        if len(digits) < 10:
            return False, "Telefone inválido."
    return True, ""

def casal_presentes_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    config_presentes, _ = ConfigPresentes.objects.get_or_create(evento=evento)
    presentes = CasouCaseiPresente.objects.for_evento(evento)
    contribuicoes = CasouCaseiContribuicaoPresente.objects.for_evento(evento).order_by('-created_at')
    total_confirmado = sum(c.presente.price for c in contribuicoes if c.status == 'CONFIRMADO')

    tab = request.GET.get('tab', 'presentes')

    catalogo_items = CatalogoPresente.objects.filter(is_active=True)
    cat_catalogo = request.GET.get('cat_catalogo', '')
    if cat_catalogo:
        catalogo_items = catalogo_items.filter(category=cat_catalogo)
    busca_catalogo = request.GET.get('busca_catalogo', '').strip()
    if busca_catalogo:
        catalogo_items = catalogo_items.filter(name__icontains=busca_catalogo)
    catalogo_categories = CatalogoPresente.CategoriaCatalogo.choices

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'save_config':
            config_presentes.sorting = request.POST.get('sorting', 'price_asc')
            config_presentes.filter_category = bool(request.POST.get('filter_category'))
            config_presentes.show_purchased = bool(request.POST.get('show_purchased'))
            config_presentes.message_card = bool(request.POST.get('message_card'))
            
            pix_type = request.POST.get('pix_key_type', '').strip()
            pix_key = request.POST.get('pix_key', '').strip()
            if pix_key:
                valid, err = validate_pix_key(pix_type, pix_key)
                if not valid:
                    messages.error(request, err)
                    config_presentes.save()
                    return redirect(f'/{evento.slug}/painel/presentes/?tab=config')
            
            config_presentes.pix_key_type = pix_type
            config_presentes.pix_key = pix_key
            config_presentes.pix_receiver_name = request.POST.get('pix_receiver_name', '').strip()
            config_presentes.pix_city = request.POST.get('pix_city', '').strip()
            evento.pix_key = pix_key
            evento.pix_key_type = pix_type
            evento.save()
            config_presentes.save()
            messages.success(request, 'Configurações de presentes atualizadas com sucesso!')
            return redirect(f'/{evento.slug}/painel/presentes/?tab=config')
        elif action == 'add_gift':
            name = request.POST.get('name', '').strip()
            price = request.POST.get('price', '0').strip()
            category = request.POST.get('category', 'Outros').strip()
            description = request.POST.get('description', '').strip()
            image = request.FILES.get('image')
            if name and price:
                try:
                    p_val = Decimal(price)
                    if p_val < 0 or p_val > Decimal('1000000.00'):
                        raise ValueError("Preço fora do limite.")
                    CasouCaseiPresente.objects.create(
                        evento=evento,
                        name=name,
                        price=p_val,
                        category=category,
                        description=description,
                        image=image
                    )
                    messages.success(request, 'Presente adicionado com sucesso!')
                except (ValueError, decimal.InvalidOperation):
                    messages.error(request, 'Valor inválido.')
            return redirect(f'/{evento.slug}/painel/presentes/?tab=presentes')
        elif action == 'escolher_catalogo':
            catalogo_id = request.POST.get('catalogo_id')
            item = get_object_or_404(CatalogoPresente, id=catalogo_id, is_active=True)
            CasouCaseiPresente.objects.create(
                evento=evento,
                catalogo_item=item,
                name=item.name,
                description=item.description,
                price=item.suggested_price,
                category=item.category,
                image=item.image
            )
            messages.success(request, f'Item "{item.name}" adicionado à sua lista de presentes!')
            return redirect(f'/{evento.slug}/painel/presentes/?tab=presentes')
        elif action == 'excluir_selecionados':
            presente_ids = request.POST.getlist('presente_ids')
            if presente_ids:
                presents_to_delete = CasouCaseiPresente.objects.filter(evento=evento, id__in=presente_ids)
                contribuicoes_count = CasouCaseiContribuicaoPresente.objects.filter(presente__in=presents_to_delete).count()
                count_p = presents_to_delete.count()
                presents_to_delete.delete()
                messages.success(request, f"{count_p} presente(s) e {contribuicoes_count} contribuição(ões) excluídos com sucesso.")
            return redirect(f'/{evento.slug}/painel/presentes/?tab=presentes')
        elif action == 'editar_presente':
            presente_id = request.POST.get('presente_id')
            presente = get_object_or_404(CasouCaseiPresente, id=presente_id, evento=evento)
            price_str = request.POST.get('price', '').strip()
            try:
                price_val = Decimal(price_str)
                if price_val < 0 or price_val > Decimal('1000000.00'):
                    raise ValueError("Preço fora do limite.")
                
                if presente.catalogo_item:
                    # Item de catálogo: APENAS o preço é atualizado. Nome, descrição, imagem, categoria ignorados.
                    presente.price = price_val
                else:
                    # Presente próprio: totalmente editável
                    presente.name = request.POST.get('name', '').strip() or presente.name
                    presente.description = request.POST.get('description', '').strip()
                    presente.category = request.POST.get('category', 'Outros').strip()
                    presente.price = price_val
                    img = request.FILES.get('image')
                    if img:
                        presente.image = img
                presente.save()
                messages.success(request, 'Presente atualizado com sucesso!')
            except (ValueError, decimal.InvalidOperation):
                messages.error(request, 'Valor inválido para o preço.')
            return redirect(f'/{evento.slug}/painel/presentes/?tab=presentes')

    categories = {}
    for p in presentes:
        cat = p.category or 'Outros'
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(p)

    ctx = get_panel_context(evento, request, 'presentes')
    ctx.update({
        'presentes': presentes,
        'categories': categories,
        'contribuicoes': contribuicoes,
        'total_confirmado': total_confirmado,
        'config_presentes': config_presentes,
        'active_tab': tab,
        'catalogo_items': catalogo_items,
        'catalogo_categories': catalogo_categories,
        'cat_catalogo': cat_catalogo,
        'busca_catalogo': busca_catalogo,
    })
    return render(request, 'eventos/presentes.html', ctx)

def casal_presentes_wizard_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    config_presentes, _ = ConfigPresentes.objects.get_or_create(evento=evento)
    step = int(request.GET.get('step', 1))

    if request.method == 'POST':
        step_action = request.POST.get('step_action')
        if step_action == '1':
            guest_count = request.POST.get('guest_count')
            if guest_count and guest_count.isdigit():
                config_presentes.guest_count = int(guest_count)
            config_presentes.save()
            return redirect(f'/{evento.slug}/painel/presentes/wizard/?step=2')
        elif step_action == '2':
            min_price = request.POST.get('min_gift_price', '100')
            try:
                config_presentes.min_gift_price = float(min_price)
            except ValueError:
                pass
            config_presentes.save()
            return redirect(f'/{evento.slug}/painel/presentes/wizard/?step=3')
        elif step_action == '3':
            pix_type = request.POST.get('pix_key_type', '').strip()
            pix_key = request.POST.get('pix_key', '').strip()
            receiver = request.POST.get('pix_receiver_name', '').strip()
            city = request.POST.get('pix_city', '').strip()

            if pix_key:
                valid, err = validate_pix_key(pix_type, pix_key)
                if not valid:
                    messages.error(request, err)
                    return redirect(f'/{evento.slug}/painel/presentes/wizard/?step=3')

            config_presentes.pix_key_type = pix_type
            config_presentes.pix_key = pix_key
            config_presentes.pix_receiver_name = receiver
            config_presentes.pix_city = city
            evento.pix_key = pix_key
            evento.pix_key_type = pix_type
            evento.save()
            config_presentes.save()
            return redirect(f'/{evento.slug}/painel/presentes/wizard/?step=4')
        elif step_action == '4':
            selected_categories = request.POST.getlist('categories')
            for cat_data in SEED_CATALOG:
                if cat_data['category'] in selected_categories:
                    for item in cat_data['items']:
                        CasouCaseiPresente.objects.get_or_create(
                            evento=evento,
                            name=item['name'],
                            defaults={
                                'price': item['price'],
                                'category': cat_data['category'],
                                'description': item['description']
                            }
                        )
            messages.success(request, 'Lista de presentes criada com sucesso!')
            return redirect('casal_presentes_view', slug=slug)

    return render(request, 'eventos/presentes_wizard.html', {
        'evento': evento,
        'config_presentes': config_presentes,
        'step': step,
        'seed_catalog': SEED_CATALOG,
    })

def casal_presentes_toggle_view(request, slug, presente_id):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)
    presente = get_object_or_404(CasouCaseiPresente, id=presente_id, evento=evento)
    presente.is_active = not presente.is_active
    presente.save()
    messages.success(request, f'Status do presente "{presente.name}" alterado.')
    return redirect('casal_presentes_view', slug=slug)

def casal_presentes_remove_view(request, slug, presente_id):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)
    presente = get_object_or_404(CasouCaseiPresente, id=presente_id, evento=evento)
    presente.delete()
    messages.success(request, 'Presente removido com sucesso.')
    return redirect('casal_presentes_view', slug=slug)

def casal_contribuicao_acao_view(request, slug, contrib_id):
    evento = get_object_or_404(Evento, slug=slug)
    
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)
        
    contrib = get_object_or_404(CasouCaseiContribuicaoPresente, id=contrib_id, presente__evento=evento)
    acao = request.POST.get('acao')
    
    if acao == 'confirmar':
        contrib.status = 'CONFIRMADO'
        contrib.save()
        messages.success(request, 'Recebimento do presente confirmado com sucesso!')
    elif acao == 'remover' or acao == 'recusar':
        contrib.delete()
        messages.success(request, 'Contribuição removida com sucesso!')
        
    return redirect('casal_presentes_view', slug=slug)

def casal_convidados_csv_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)
        
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="convidados_{evento.slug}.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Nome', 'E-mail', 'Telefone', 'Status', 'Permite Acompanhante', 'Nome do Acompanhante'])
    
    for c in Convidado.objects.for_evento(evento):
        writer.writerow([c.name, c.email or '', c.phone or '', c.get_status_display(), 'Sim' if c.plus_one_allowed else 'Não', c.plus_one_name or ''])
        
    return response

def casal_site_view(request, slug):
    return redirect('casal_paginas_list_view', slug=slug)

def casal_paginas_list_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    paginas = Pagina.objects.for_evento(evento)

    if request.method == 'POST':
        action = request.POST.get('action')
        pagina_id = request.POST.get('pagina_id')
        pagina = get_object_or_404(Pagina, id=pagina_id, evento=evento)

        if action == 'toggle':
            if not pagina.is_home:
                pagina.is_active = not pagina.is_active
                pagina.save()
                messages.success(request, f'Status da página "{pagina.title}" alterado com sucesso!')
        elif action == 'subir':
            prev_pag = paginas.filter(order__lt=pagina.order).order_by('-order').first()
            if prev_pag:
                pagina.order, prev_pag.order = prev_pag.order, pagina.order
                pagina.save()
                prev_pag.save()
        elif action == 'descer':
            next_pag = paginas.filter(order__gt=pagina.order).order_by('order').first()
            if next_pag:
                pagina.order, next_pag.order = next_pag.order, pagina.order
                pagina.save()
                next_pag.save()

        return redirect('casal_paginas_list_view', slug=slug)

    ctx = get_panel_context(evento, request, 'site')
    ctx.update({'paginas': paginas})
    return render(request, 'eventos/paginas_list.html', ctx)

def casal_pagina_edit_view(request, slug, pagina_id):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    pagina = get_object_or_404(Pagina, id=pagina_id, evento=evento)
    blocos = BlocoPagina.objects.filter(pagina=pagina)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_bloco':
            tipo = request.POST.get('tipo', 'TEXTO')
            content = request.POST.get('content', '').strip()
            image = request.FILES.get('image')
            max_order = blocos.aggregate(models.Max('order'))['order__max'] or 0
            BlocoPagina.objects.create(
                pagina=pagina,
                tipo=tipo,
                content=content,
                image=image,
                order=max_order + 1
            )
            messages.success(request, 'Bloco adicionado com sucesso!')
        elif action == 'remove_bloco':
            bloco_id = request.POST.get('bloco_id')
            bloco = get_object_or_404(BlocoPagina, id=bloco_id, pagina=pagina)
            bloco.delete()
            messages.success(request, 'Bloco removido com sucesso!')
        elif action == 'subir_bloco':
            bloco_id = request.POST.get('bloco_id')
            bloco = get_object_or_404(BlocoPagina, id=bloco_id, pagina=pagina)
            prev_b = blocos.filter(order__lt=bloco.order).order_by('-order').first()
            if prev_b:
                bloco.order, prev_b.order = prev_b.order, bloco.order
                bloco.save()
                prev_b.save()
        elif action == 'descer_bloco':
            bloco_id = request.POST.get('bloco_id')
            bloco = get_object_or_404(BlocoPagina, id=bloco_id, pagina=pagina)
            next_b = blocos.filter(order__gt=bloco.order).order_by('order').first()
            if next_b:
                bloco.order, next_b.order = next_b.order, bloco.order
                bloco.save()
                next_b.save()

        return redirect('casal_pagina_edit_view', slug=slug, pagina_id=pagina_id)

    ctx = get_panel_context(evento, request, 'site')
    ctx.update({'pagina': pagina, 'blocos': blocos})
    return render(request, 'eventos/pagina_edit.html', ctx)

def casal_paginas_reordenar_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return HttpResponse("Não autorizado", status=403)

    if request.method == 'POST':
        pagina_ids = request.POST.getlist('pagina_ids[]') or request.POST.getlist('pagina_ids')
        if not pagina_ids:
            pagina_ids_str = request.POST.get('pagina_ids', '')
            if pagina_ids_str:
                pagina_ids = [pid.strip() for pid in pagina_ids_str.split(',') if pid.strip()]

        paginas_evento = {str(p.id): p for p in Pagina.objects.for_evento(evento)}
        
        valid_ids = []
        for pid in pagina_ids:
            pid_str = str(pid).strip()
            if pid_str in paginas_evento:
                valid_ids.append(paginas_evento[pid_str])

        home_pag = Pagina.objects.for_evento(evento).filter(is_home=True).first()
        if not home_pag:
            home_pag = Pagina.objects.for_evento(evento).filter(slug='inicio').first()

        if home_pag:
            valid_ids = [p for p in valid_ids if p.id != home_pag.id]
            valid_ids.insert(0, home_pag)

        received_ids = {p.id for p in valid_ids}
        for p in Pagina.objects.for_evento(evento):
            if p.id not in received_ids:
                valid_ids.append(p)

        for idx, pag in enumerate(valid_ids):
            pag.order = idx
            pag.save()

        return HttpResponse("OK", status=200)

    return HttpResponse("Método não permitido", status=405)

def casal_conta_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    if not request.user.is_authenticated:
        return redirect('casal_login_view', slug=slug)

    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        bio = request.POST.get('bio', '').strip()

        request.user.first_name = first_name
        request.user.save()

        profile.phone = phone
        profile.bio = bio
        profile.save()

        messages.success(request, 'Informações da conta atualizadas com sucesso!')
        return redirect('casal_conta_view', slug=slug)

    name_source = request.user.first_name or request.user.email or "UC"
    parts = name_source.split()
    if len(parts) >= 2:
        initials = (parts[0][0] + parts[1][0]).upper()
    else:
        initials = name_source[:2].upper()

    ctx = get_panel_context(evento, request, 'conta')
    ctx.update({
        'profile': profile,
        'initials': initials,
    })
    return render(request, 'eventos/conta.html', ctx)

def casal_configuracoes_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    ctx = get_panel_context(evento, request, 'configuracoes')
    return render(request, 'eventos/configuracoes.html', ctx)

ALLOWED_FONTS = ['classic', 'modern', 'elegant', 'clean', 'romantic']
ALLOWED_COLORS = ['#e11d48', '#d97706', '#059669', '#1e3a8a', '#475569', '#fb7185', '#0f172a', '#db2777', '#7c3aed']

def sanitize_html(text):
    if not text:
        return ""
    allowed_tags = ['p', 'b', 'strong', 'i', 'em', 'ul', 'ol', 'li', 'br']
    escaped = html.escape(text)
    for tag in allowed_tags:
        escaped = escaped.replace(f'&lt;{tag}&gt;', f'<{tag}>').replace(f'&lt;/{tag}&gt;', f'</{tag}>')
    return escaped

def casal_layout_editor_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    config_layout, _ = ConfigLayout.objects.get_or_create(evento=evento)
    if not config_layout.draft_couple_names:
        config_layout.discard_draft()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'salvar':
            config_layout.publish_draft()
            messages.success(request, 'Ajustes de layout salvos e publicados com sucesso!')
            return redirect('casal_layout_editor_view', slug=slug)
        elif action == 'descartar':
            config_layout.discard_draft()
            messages.success(request, 'Rascunho descartado com sucesso!')
            return redirect('casal_layout_editor_view', slug=slug)
        elif action == 'update_capa':
            config_layout.draft_couple_names = request.POST.get('couple_names', evento.couple_names).strip()
            date_str = request.POST.get('date', '').strip()
            if date_str:
                from datetime import datetime
                try:
                    config_layout.draft_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                except ValueError:
                    pass
            if 'cover_image' in request.FILES:
                config_layout.draft_cover_image = request.FILES['cover_image']
            config_layout.has_draft = True
            config_layout.save()
            messages.success(request, 'Capa atualizada no rascunho.')
            return redirect('casal_layout_editor_view', slug=slug)
        elif action == 'update_template':
            tpl = request.POST.get('template', 'classico')
            ficha = get_template_by_slug(tpl)
            if ficha:
                config_layout.draft_template = ficha['slug']
                config_layout.draft_font_couple = ficha.get('font_couple', 'classic')
                config_layout.draft_font_titles = ficha.get('font_titles', 'classic')
                config_layout.draft_font_menu = ficha.get('font_menu', 'classic')
                config_layout.draft_font_texts = ficha.get('font_texts', 'clean')
                config_layout.draft_primary_color = ficha.get('primary_color', '#e11d48')
                config_layout.draft_secondary_color = ficha.get('secondary_color', '#475569')
                config_layout.has_draft = True
                config_layout.save()
                messages.success(request, f"Template '{ficha['nome']}' aplicado ao rascunho com sucesso!")
            else:
                messages.error(request, "Template inválido selecionado.")
            return redirect('casal_layout_editor_view', slug=slug)
        elif action == 'update_fontes_avancadas':
            fc = request.POST.get('font_couple', 'classic')
            ft = request.POST.get('font_titles', 'classic')
            fm = request.POST.get('font_menu', 'classic')
            fx = request.POST.get('font_texts', 'classic')
            if fc in ALLOWED_FONTS:
                config_layout.draft_font_couple = fc
            if ft in ALLOWED_FONTS:
                config_layout.draft_font_titles = ft
            if fm in ALLOWED_FONTS:
                config_layout.draft_font_menu = fm
            if fx in ALLOWED_FONTS:
                config_layout.draft_font_texts = fx
            config_layout.has_draft = True
            config_layout.save()
            messages.success(request, 'Fontes atualizadas no rascunho.')
            return redirect('casal_layout_editor_view', slug=slug)
        elif action == 'update_menu':
            config_layout.draft_show_menu_label = bool(request.POST.get('show_menu_label'))
            config_layout.has_draft = True
            config_layout.save()
            messages.success(request, 'Configuração do menu atualizada no rascunho.')
            return redirect('casal_layout_editor_view', slug=slug)
        elif action == 'update_modules':
            mods = request.POST.get('modules', '').strip()
            if mods:
                config_layout.draft_modules = mods
            config_layout.has_draft = True
            config_layout.save()
            messages.success(request, 'Módulos atualizados no rascunho.')
            return redirect('casal_layout_editor_view', slug=slug)

    # Filtros da Galeria de Templates
    estilo_filter = request.GET.get('estilo', '')
    cor_filter = request.GET.get('cor', '')
    ordenar = request.GET.get('ordenar', '')

    templates_lista = list(TEMPLATES_CASOUCASEI)
    if estilo_filter:
        templates_lista = [t for t in templates_lista if t['estilo_lower'] == estilo_filter.lower()]
    if cor_filter:
        templates_lista = [t for t in templates_lista if any(c.lower() == cor_filter.lower() for c in t['cores_principais'])]

    ctx = get_panel_context(evento, request, 'site')
    ctx.update({
        'config_layout': config_layout,
        'allowed_fonts': ALLOWED_FONTS,
        'allowed_colors': ALLOWED_COLORS,
        'templates_lista': templates_lista,
        'estilo_filter': estilo_filter,
        'cor_filter': cor_filter,
        'ordenar': ordenar,
    })
    return render(request, 'eventos/layout_editor.html', ctx)

@xframe_options_sameorigin
def casal_layout_preview_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return HttpResponse("Prévia bloqueada para quem não é dono", status=403)

    config_layout, _ = ConfigLayout.objects.get_or_create(evento=evento)
    site_data = config_layout.get_preview_data()

    if not evento.paginas.exists():
        evento.create_default_pages()
    paginas_ativas = Pagina.objects.for_evento(evento).filter(is_active=True).order_by('order')
    home_page = paginas_ativas.filter(is_home=True).first()

    galeria = evento.fotos_galeria.all()
    mensagens_aprovadas = CasouCaseiMensagem.objects.for_evento(evento).filter(status='APROVADO').order_by('-created_at')
    presentes = CasouCaseiPresente.objects.for_evento(evento).order_by('-created_at')

    blocos = home_page.blocos.all() if home_page else []
    for b in blocos:
        if b.content:
            b.sanitized_content = sanitize_html(b.content)

    return render(request, 'eventos/site_casal.html', {
        'evento': evento,
        'site_data': site_data,
        'is_preview': True,
        'paginas_ativas': paginas_ativas,
        'pagina_atual': home_page,
        'blocos': blocos,
        'galeria': galeria,
        'mensagens': mensagens_aprovadas,
        'presentes': presentes,
    })

def casal_mensagens_gerenciar_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    config_mensagens, _ = ConfigMensagens.objects.get_or_create(evento=evento)
    tab = request.GET.get('tab', 'aguardando')

    mensagens = CasouCaseiMensagem.objects.for_evento(evento)
    if tab == 'aguardando':
        mensagens = mensagens.filter(status='PENDENTE').order_by('-created_at')
    elif tab == 'aprovadas':
        mensagens = mensagens.filter(status='APROVADO').order_by('-created_at')
    elif tab == 'removidas':
        mensagens = mensagens.filter(status='REMOVIDO').order_by('-created_at')
    else:
        mensagens = mensagens.none()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'save_config':
            config_mensagens.moderate_messages = bool(request.POST.get('moderate_messages'))
            config_mensagens.show_messages_home = bool(request.POST.get('show_messages_home'))
            config_mensagens.save()
            messages.success(request, 'Configurações do mural atualizadas com sucesso!')
            return redirect(f'/{evento.slug}/painel/site/mensagens/?tab=config')

    pending_count = CasouCaseiMensagem.objects.for_evento(evento).filter(status='PENDENTE').count()

    ctx = get_panel_context(evento, request, 'mensagens_gerenciar')
    ctx.update({
        'mensagens': mensagens,
        'config_mensagens': config_mensagens,
        'active_tab': tab,
        'pending_count': pending_count,
    })
    return render(request, 'eventos/mensagens_gerenciar.html', ctx)

def casal_mensagem_gerenciar_acao_view(request, slug, msg_id):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    mensagem = get_object_or_404(CasouCaseiMensagem, id=msg_id, evento=evento)
    acao = request.POST.get('acao')

    tab = 'aguardando'
    if acao == 'aprovar':
        mensagem.status = 'APROVADO'
        mensagem.save()
        messages.success(request, 'Mensagem aprovada com sucesso!')
        tab = 'aguardando'
    elif acao == 'remover':
        mensagem.status = 'REMOVIDO'
        mensagem.save()
        messages.success(request, 'Mensagem removida com sucesso!')
        tab = 'aguardando'
    elif acao == 'restaurar':
        mensagem.status = 'PENDENTE'
        mensagem.save()
        messages.success(request, 'Mensagem restaurada para aguardando!')
        tab = 'removidas'

    return redirect(f'/{evento.slug}/painel/site/mensagens/?tab={tab}')

ALLOWED_CONVITE_MODELS = ['minimal', 'rustico', 'classico']

def casal_convite_digital_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    convite, _ = ConviteDigital.objects.get_or_create(evento=evento)
    if not convite.draft_couple_names:
        convite.discard_draft()

    ctx = get_panel_context(evento, request, 'convites')
    ctx.update({'convite': convite})
    return render(request, 'eventos/convite_digital_hub.html', ctx)

def casal_convite_digital_editor_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    convite, _ = ConviteDigital.objects.get_or_create(evento=evento)
    
    selected_model = request.GET.get('model')
    if selected_model in ALLOWED_CONVITE_MODELS:
        convite.draft_model_name = selected_model
        convite.has_draft = True
        convite.save()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'salvar':
            convite.publish_draft()
            messages.success(request, 'Convite digital salvo e publicado com sucesso!')
            return redirect('casal_convite_digital_view', slug=slug)
        elif action == 'descartar':
            convite.discard_draft()
            messages.success(request, 'Rascunho descartado com sucesso!')
            return redirect('casal_convite_digital_view', slug=slug)
        elif action == 'update_fields':
            m_name = request.POST.get('model_name', 'classico')
            if m_name in ALLOWED_CONVITE_MODELS:
                convite.draft_model_name = m_name
            
            convite.draft_couple_names = request.POST.get('couple_names', evento.couple_names).strip()
            convite.draft_opening_text = request.POST.get('opening_text', '').strip()
            convite.draft_location = request.POST.get('location', '').strip()
            convite.draft_date_time = request.POST.get('date_time', '').strip()
            convite.draft_message = request.POST.get('message', '').strip()
            convite.draft_rsvp_button_text = request.POST.get('rsvp_button_text', 'Confirmar presença').strip()
            convite.draft_gifts_button_text = request.POST.get('gifts_button_text', 'Lista de presentes').strip()
            
            if 'background_image' in request.FILES:
                convite.draft_background_image = request.FILES['background_image']
            
            bg_col = request.POST.get('background_color', '#ffffff').strip()
            if bg_col.startswith('#') and len(bg_col) <= 7:
                convite.draft_background_color = bg_col

            pri_col = request.POST.get('primary_color', '#e11d48').strip()
            if pri_col.startswith('#') and len(pri_col) <= 7:
                convite.draft_primary_color = pri_col

            font = request.POST.get('font', 'classic')
            if font in ALLOWED_FONTS:
                convite.draft_font = font

            convite.has_draft = True
            convite.save()
            messages.success(request, 'Rascunho atualizado com sucesso!')
            return redirect('casal_convite_digital_editor_view', slug=slug)

    return render(request, 'eventos/convite_digital_editor.html', {
        'evento': evento,
        'convite': convite,
    })
