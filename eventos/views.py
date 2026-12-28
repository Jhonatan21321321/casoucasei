from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import Http404
from .models import Evento, CasouCaseiFotoGaleria, CasouCaseiMensagem, CasouCaseiPresente, CasouCaseiContribuicaoPresente, Pagina, BlocoPagina, ConfigLayout, ConviteDigital, AlbumFoto
import html

def sanitize_html(text):
    if not text:
        return ""
    allowed_tags = ['p', 'b', 'strong', 'i', 'em', 'ul', 'ol', 'li', 'br']
    escaped = html.escape(text)
    for tag in allowed_tags:
        escaped = escaped.replace(f'&lt;{tag}&gt;', f'<{tag}>').replace(f'&lt;/{tag}&gt;', f'</{tag}>')
    return escaped

def handle_public_post(request, evento, slug):
    form_type = request.POST.get('form_type')
    
    if form_type == 'mensagem':
        honeypot = request.POST.get('website', '')
        if honeypot:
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
            
    elif form_type == 'presente':
        presente_id = request.POST.get('presente_id')
        contributor_name = request.POST.get('contributor_name', '').strip()
        message_text = request.POST.get('message', '').strip()
        
        presente = get_object_or_404(CasouCaseiPresente, id=presente_id, evento=evento)
        
        if not contributor_name:
            messages.error(request, 'Informe o seu nome para registrar o presente.')
        else:
            CasouCaseiContribuicaoPresente.objects.create(
                presente=presente,
                contributor_name=contributor_name,
                message=message_text,
                status='PENDENTE'
            )
            messages.success(request, f'Obrigado por presentear! O pagamento de {presente.name} (R$ {presente.price}) foi sinalizado. Os noivos confirmarão em breve.')

def evento_publico_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    config_layout, _ = ConfigLayout.objects.get_or_create(evento=evento)
    site_data = config_layout.get_public_data()

    if not evento.paginas.exists():
        evento.create_default_pages()
    paginas_ativas = Pagina.objects.for_evento(evento).filter(is_active=True).order_by('order')
    home_page = paginas_ativas.filter(is_home=True).first()

    if request.method == 'POST':
        handle_public_post(request, evento, slug)
        return redirect('evento_publico_view', slug=slug)

    galeria = evento.fotos_galeria.all()
    mensagens_aprovadas = CasouCaseiMensagem.objects.for_evento(evento).filter(status='APROVADO').order_by('-created_at')
    presentes = CasouCaseiPresente.objects.for_evento(evento).order_by('-created_at')

    blocos = home_page.blocos.all() if home_page else []
    for b in blocos:
        if b.content:
            b.sanitized_content = sanitize_html(b.content)

    albuns_vinculados = home_page.albuns_vinculados.all() if home_page else []

    return render(request, 'eventos/site_casal.html', {
        'evento': evento,
        'site_data': site_data,
        'paginas_ativas': paginas_ativas,
        'pagina_atual': home_page,
        'blocos': blocos,
        'galeria': galeria,
        'mensagens': mensagens_aprovadas,
        'presentes': presentes,
        'albuns_vinculados': albuns_vinculados,
    })

def evento_pagina_publica_view(request, slug, page_slug):
    evento = get_object_or_404(Evento, slug=slug)
    config_layout, _ = ConfigLayout.objects.get_or_create(evento=evento)
    site_data = config_layout.get_public_data()

    if not evento.paginas.exists():
        evento.create_default_pages()
    paginas_ativas = Pagina.objects.for_evento(evento).filter(is_active=True).order_by('order')
    pagina = get_object_or_404(Pagina, evento=evento, slug=page_slug)

    if not pagina.is_active:
        raise Http404("Página desabilitada ou não encontrada.")

    if request.method == 'POST':
        handle_public_post(request, evento, slug)
        return redirect('evento_pagina_publica_view', slug=slug, page_slug=page_slug)

    galeria = evento.fotos_galeria.all()
    mensagens_aprovadas = CasouCaseiMensagem.objects.for_evento(evento).filter(status='APROVADO').order_by('-created_at')
    presentes = CasouCaseiPresente.objects.for_evento(evento).order_by('-created_at')

    blocos = pagina.blocos.all()
    for b in blocos:
        if b.content:
            b.sanitized_content = sanitize_html(b.content)

    albuns_vinculados = pagina.albuns_vinculados.all()

    return render(request, 'eventos/site_casal.html', {
        'evento': evento,
        'site_data': site_data,
        'paginas_ativas': paginas_ativas,
        'pagina_atual': pagina,
        'blocos': blocos,
        'galeria': galeria,
        'mensagens': mensagens_aprovadas,
        'presentes': presentes,
        'albuns_vinculados': albuns_vinculados,
    })

def evento_convite_digital_publico_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    convite, _ = ConviteDigital.objects.get_or_create(evento=evento)
    convite_data = convite.get_public_data()
    return render(request, 'eventos/convite_digital_publico.html', {
        'evento': evento,
        'convite_data': convite_data,
    })
