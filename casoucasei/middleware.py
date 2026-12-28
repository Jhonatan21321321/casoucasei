from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponsePermanentRedirect
from eventos.models import Evento, SlugAntigo

class SlugRedirectionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path_parts = request.path.strip('/').split('/')
        if len(path_parts) >= 2 and path_parts[1] == 'painel':
            old_slug = path_parts[0]
            if not Evento.objects.filter(slug=old_slug).exists():
                slug_antigo = SlugAntigo.objects.filter(slug=old_slug).first()
                if slug_antigo:
                    new_path = request.path.replace(f"/{old_slug}/painel/", f"/{slug_antigo.evento.slug}/painel/", 1)
                    return HttpResponsePermanentRedirect(new_path)
        elif len(path_parts) >= 2 and path_parts[1] == 'pagina':
            old_slug = path_parts[0]
            if not Evento.objects.filter(slug=old_slug).exists():
                slug_antigo = SlugAntigo.objects.filter(slug=old_slug).first()
                if slug_antigo:
                    new_path = request.path.replace(f"/{old_slug}/pagina/", f"/{slug_antigo.evento.slug}/pagina/", 1)
                    return HttpResponsePermanentRedirect(new_path)
        elif len(path_parts) >= 1 and path_parts[0]:
            old_slug = path_parts[0]
            # Se não é evento ativo nem rota reservada/estática conhecida
            reserved = ['admin', 'healthz', 'accounts', 'painel', 'media', 'static', 'convite']
            if old_slug not in reserved and not Evento.objects.filter(slug=old_slug).exists():
                slug_antigo = SlugAntigo.objects.filter(slug=old_slug).first()
                if slug_antigo:
                    new_path = request.path.replace(f"/{old_slug}/", f"/{slug_antigo.evento.slug}/", 1)
                    return HttpResponsePermanentRedirect(new_path)

        return self.get_response(request)
