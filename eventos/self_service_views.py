from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.utils.text import slugify
from eventos.models import Evento
from datetime import date
import re

@login_required
def selecionar_casamento_view(request):
    list(messages.get_messages(request))
    email = request.user.email
    eventos = [ev for ev in Evento.objects.all() if ev.is_email_authorized(email)]
    
    if len(eventos) == 1:
        return redirect('casal_dashboard_view', slug=eventos[0].slug)
    elif len(eventos) == 0:
        return redirect('criar_casamento')

    return render(request, 'eventos/selecionar_casamento.html', {'eventos': eventos, 'email': email})

@login_required
def criar_casamento_view(request):
    list(messages.get_messages(request))
    email = request.user.email

    # Cada conta Google tem no máximo UM casamento. Redirecionar ao painel se já tiver.
    eventos_autorizados = [ev for ev in Evento.objects.all() if ev.is_email_authorized(email)]
    if eventos_autorizados:
        if len(eventos_autorizados) == 1:
            return redirect('casal_dashboard_view', slug=eventos_autorizados[0].slug)
        else:
            return redirect('selecionar_casamento')

    if 'wedding_draft' not in request.session:
        request.session['wedding_draft'] = {
            'step': 1,
            'partner1': '',
            'partner2': '',
            'email_amor': '',
            'date': '',
            'style': '',
            'colors': [],
            'slug': ''
        }

    draft = request.session['wedding_draft']

    if request.method == 'POST':
        action = request.POST.get('action', 'next')
        step = int(request.POST.get('step', 1))

        if action == 'back':
            if step > 1:
                draft['step'] = step - 1
                request.session['wedding_draft'] = draft
                request.session.modified = True
            return redirect('criar_casamento')

        if step == 1:
            p1 = request.POST.get('partner1', '').strip()
            p2 = request.POST.get('partner2', '').strip()
            if not p1 or not p2:
                messages.error(request, 'Preencha os nomes de ambos.')
                return redirect('criar_casamento')
            draft['partner1'] = p1
            draft['partner2'] = p2
            # Sugerir slug automático no passo 6 se estiver vazio
            couple_names_full = f"{p1} e {p2}"
            draft['slug'] = slugify(couple_names_full)
            draft['step'] = 2
        elif step == 2:
            email_amor = request.POST.get('email_amor', '').strip()
            draft['email_amor'] = email_amor
            draft['step'] = 3
        elif step == 3:
            wedding_date = request.POST.get('date', '').strip()
            draft['date'] = wedding_date
            draft['step'] = 4
        elif step == 4:
            style = request.POST.get('style', '').strip()
            draft['style'] = style
            draft['step'] = 5
        elif step == 5:
            colors = request.POST.getlist('colors')
            draft['colors'] = colors[:2]
            draft['step'] = 6
        elif step == 6:
            slug_input = request.POST.get('slug', '').strip()
            slug = slugify(slug_input)
            draft['slug'] = slug_input

            is_valid_slug = (
                len(slug) >= 3 and
                not slug[0].isdigit() and
                bool(re.match(r'^[a-z][a-z0-9\-]*$', slug)) and
                not Evento.objects.filter(slug=slug).exists()
            )

            if not is_valid_slug:
                messages.error(request, 'Endereço inválido ou já em uso. Mínimo 3 letras, sem números no início, sem acentos, espaços ou caracteres especiais.')
                request.session['wedding_draft'] = draft
                request.session.modified = True
                styles = ["Clássico", "Campo", "Moderno", "Praia", "Rústico", "Me surpreenda"]
                colors = ["Vermelho", "Rosa", "Roxo", "Lilás", "Azul", "Verde", "Amarelo", "Dourado", "Laranja", "Marrom", "Bege", "Cinza", "Branco", "Preto"]
                return render(request, 'eventos/criar_casamento.html', {'draft': draft, 'step': 6, 'email': email, 'styles': styles, 'colors': colors})

            # Servidor bloqueia criação de segundo evento (dupla checagem)
            if [ev for ev in Evento.objects.all() if ev.is_email_authorized(email)]:
                messages.error(request, 'Você já possui um casamento cadastrado.')
                return redirect('homepage')

            couple_names = f"{draft['partner1']} & {draft['partner2']}"
            title = f"Casamento {couple_names}"
            wedding_date = draft['date'] or str(date.today())

            emails_list = [email]
            if draft['email_amor']:
                emails_list.append(draft['email_amor'])
            couple_emails_str = ", ".join(emails_list)

            evento = Evento.objects.create(
                title=title,
                slug=slug,
                couple_names=couple_names,
                couple_email=email,
                couple_emails=couple_emails_str,
                date=wedding_date,
                style=draft.get('style'),
                colors=", ".join(draft.get('colors', []))
            )
            evento.create_default_pages()

            if 'wedding_draft' in request.session:
                del request.session['wedding_draft']

            request.session[f'evento_painel_{evento.id}'] = True
            messages.success(request, 'Casamento criado com sucesso! Bem-vindo ao seu painel.')
            return redirect('casal_dashboard_view', slug=evento.slug)

        request.session['wedding_draft'] = draft
        request.session.modified = True
        return redirect('criar_casamento')

    current_step = draft.get('step', 1)
    styles = ["Clássico", "Campo", "Moderno", "Praia", "Rústico", "Me surpreenda"]
    colors = ["Vermelho", "Rosa", "Roxo", "Lilás", "Azul", "Verde", "Amarelo", "Dourado", "Laranja", "Marrom", "Bege", "Cinza", "Branco", "Preto"]
    return render(request, 'eventos/criar_casamento.html', {'draft': draft, 'step': current_step, 'email': email, 'styles': styles, 'colors': colors})

def universal_logout_view(request):
    list(messages.get_messages(request))
    keys_to_delete = [k for k in request.session.keys() if k.startswith('evento_painel_')]
    for k in keys_to_delete:
        del request.session[k]
    logout(request)
    return redirect('homepage')
