from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import Http404, JsonResponse
from eventos.models import Evento, Enquete, OpcaoEnquete, Pagina
from .painel_views import check_evento_auth, get_panel_context

def casal_enquetes_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'criar':
            if Enquete.objects.for_evento(evento).count() >= 5:
                messages.error(request, 'Limite máximo de 5 enquetes atingido por evento.')
                return redirect('casal_enquetes_view', slug=slug)

            question = request.POST.get('question', '').strip()
            tipo_resposta = request.POST.get('tipo_resposta', 'unica')
            mostrar_resultado = request.POST.get('mostrar_resultado', 'apos_votar')
            
            if not question:
                messages.error(request, 'A pergunta da enquete é obrigatória.')
                return redirect('casal_enquetes_view', slug=slug)

            enquete = Enquete.objects.create(
                evento=evento,
                question=question,
                tipo_resposta=tipo_resposta,
                mostrar_resultado=mostrar_resultado
            )

            # Criar opções (de 2 a 8)
            opcoes_raw = request.POST.getlist('opcoes')
            for op_text in opcoes_raw:
                op_text = op_text.strip()
                if op_text and len(OpcaoEnquete.objects.filter(enquete=enquete)) < 8:
                    OpcaoEnquete.objects.create(enquete=enquete, text=op_text)

            if enquete.opcoes.count() < 2:
                enquete.delete()
                messages.error(request, 'Uma enquete precisa ter pelo menos 2 opções válidas.')
            else:
                messages.success(request, 'Enquete criada com sucesso!')
            return redirect('casal_enquetes_view', slug=slug)

    enquetes = Enquete.objects.for_evento(evento)
    paginas = Pagina.objects.for_evento(evento)
    ctx = get_panel_context(evento, request, 'site')
    ctx.update({
        'enquetes': enquetes,
        'paginas': paginas,
    })
    return render(request, 'eventos/enquetes_hub.html', ctx)

def casal_enquete_detail_view(request, slug, enquete_id):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    enquete = get_object_or_404(Enquete, id=enquete_id, evento=evento)
    paginas = Pagina.objects.for_evento(evento)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'atualizar':
            enquete.question = request.POST.get('question', enquete.question).strip()
            enquete.tipo_resposta = request.POST.get('tipo_resposta', enquete.tipo_resposta)
            enquete.mostrar_resultado = request.POST.get('mostrar_resultado', enquete.mostrar_resultado)
            
            pagina_id = request.POST.get('pagina_id')
            if pagina_id:
                enquete.pagina_vinculada = get_object_or_404(Pagina, id=pagina_id, evento=evento)
            else:
                enquete.pagina_vinculada = None
            enquete.save()
            messages.success(request, 'Enquete atualizada com sucesso!')
            return redirect('casal_enquete_detail_view', slug=slug, enquete_id=enquete.id)
        elif action == 'adicionar_opcao':
            text = request.POST.get('opcao_text', '').strip()
            if text and enquete.opcoes.count() < 8:
                OpcaoEnquete.objects.create(enquete=enquete, text=text)
                messages.success(request, 'Opção adicionada!')
            else:
                messages.error(request, 'Opção inválida ou limite de 8 opções atingido.')
            return redirect('casal_enquete_detail_view', slug=slug, enquete_id=enquete.id)

    ctx = get_panel_context(evento, request, 'site')
    ctx.update({
        'enquete': enquete,
        'paginas': paginas,
    })
    return render(request, 'eventos/enquete_detail.html', ctx)

def casal_enquete_acao_view(request, slug, enquete_id):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    enquete = get_object_or_404(Enquete, id=enquete_id, evento=evento)
    acao = request.POST.get('acao')

    if acao == 'toggle_aberta':
        enquete.is_aberta = not enquete.is_aberta
        enquete.save()
        status_txt = "aberta" if enquete.is_aberta else "encerrada"
        messages.success(request, f"Enquete {status_txt} com sucesso!")
    elif acao == 'remover':
        enquete.delete()
        messages.success(request, 'Enquete removida com sucesso!')
        return redirect('casal_enquetes_view', slug=slug)

    return redirect('casal_enquete_detail_view', slug=slug, enquete_id=enquete.id)
