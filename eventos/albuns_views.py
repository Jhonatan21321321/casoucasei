from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import Http404, JsonResponse
from eventos.models import Evento, AlbumFoto, FotoAlbum, Pagina, process_album_image
from .painel_views import check_evento_auth, get_panel_context

def casal_albuns_view(request, slug):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'criar':
            title = request.POST.get('title', '').strip()
            if title:
                AlbumFoto.objects.create(evento=evento, title=title)
                messages.success(request, 'Álbum criado com sucesso!')
            else:
                messages.error(request, 'Informe o nome do álbum.')
            return redirect('casal_albuns_view', slug=slug)

    albuns = AlbumFoto.objects.for_evento(evento)
    ctx = get_panel_context(evento, request, 'site')
    ctx.update({'albuns': albuns})
    return render(request, 'eventos/albuns_hub.html', ctx)

def casal_album_detail_view(request, slug, album_id):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    album = get_object_or_404(AlbumFoto, id=album_id, evento=evento)
    paginas = Pagina.objects.for_evento(evento)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'atualizar_info':
            album.title = request.POST.get('title', album.title).strip()
            album.description = request.POST.get('description', '').strip()
            album.save()
            messages.success(request, 'Informações do álbum atualizadas!')
            return redirect('casal_album_detail_view', slug=slug, album_id=album.id)
        elif action == 'vincular_pagina':
            pagina_id = request.POST.get('pagina_id')
            estilo = request.POST.get('estilo_exibicao', 'grade')
            if pagina_id:
                album.pagina_vinculada = get_object_or_404(Pagina, id=pagina_id, evento=evento)
            else:
                album.pagina_vinculada = None
            if estilo in ['grade', 'mosaico', 'carrossel']:
                album.estilo_exibicao = estilo
            album.save()
            messages.success(request, 'Configuração de exibição e vínculo atualizada!')
            return redirect('casal_album_detail_view', slug=slug, album_id=album.id)
        elif action == 'adicionar_fotos':
            files = request.FILES.getlist('fotos')
            if files:
                for f in files:
                    try:
                        processed = process_album_image(f)
                        FotoAlbum.objects.create(album=album, image=processed)
                    except Exception as e:
                        messages.error(request, f"Erro ao enviar {f.name}: {e}")
                messages.success(request, 'Fotos enviadas com sucesso!')
            return redirect('casal_album_detail_view', slug=slug, album_id=album.id)
        elif action == 'atualizar_legendas':
            for foto in album.fotos.all():
                legenda = request.POST.get(f'caption_{foto.id}', '').strip()
                if legenda != foto.caption:
                    foto.caption = legenda
                    foto.save()
            messages.success(request, 'Legendas atualizadas com sucesso!')
            return redirect('casal_album_detail_view', slug=slug, album_id=album.id)

    ctx = get_panel_context(evento, request, 'site')
    ctx.update({
        'album': album,
        'paginas': paginas,
    })
    return render(request, 'eventos/album_detail.html', ctx)

def casal_album_foto_acao_view(request, slug, album_id, foto_id):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    album = get_object_or_404(AlbumFoto, id=album_id, evento=evento)
    foto = get_object_or_404(FotoAlbum, id=foto_id, album=album)
    acao = request.POST.get('acao')

    if acao == 'remover':
        if album.cover_foto == foto:
            album.cover_foto = None
            album.save()
        foto.delete()
        messages.success(request, 'Foto removida do álbum.')
    elif acao == 'capa':
        album.cover_foto = foto
        album.save()
        messages.success(request, 'Foto definida como capa do álbum.')

    return redirect('casal_album_detail_view', slug=slug, album_id=album.id)

def casal_album_remover_view(request, slug, album_id):
    evento = get_object_or_404(Evento, slug=slug)
    if not check_evento_auth(request, evento):
        return redirect('casal_login_view', slug=slug)

    album = get_object_or_404(AlbumFoto, id=album_id, evento=evento)
    if request.method == 'POST':
        album.delete()
        messages.success(request, 'Álbum removido com sucesso!')
    return redirect('casal_albuns_view', slug=slug)
