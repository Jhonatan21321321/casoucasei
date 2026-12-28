from eventos.templates_data import TEMPLATES_CASOUCASEI, get_template_by_slug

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
    if ordenar == 'novidades':
        # Mantém ordem ou inverte recém chegados
        pass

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
