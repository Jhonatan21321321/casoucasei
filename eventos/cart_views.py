from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import HttpResponse
from django.core.cache import cache
from decimal import Decimal
from .models import Evento, CasouCaseiPresente, CasouCaseiContribuicaoPresente

def get_cart_session_key(slug):
    return f'cart_{slug}'

def get_cart_data(request, evento):
    cart_key = get_cart_session_key(evento.slug)
    cart = request.session.get(cart_key, {})
    items = []
    total = Decimal('0.00')
    count = 0
    for p_id_str, qty in list(cart.items()):
        try:
            p_id = int(p_id_str)
            presente = CasouCaseiPresente.objects.filter(evento=evento, id=p_id).first()
            if not presente:
                continue
            qty = max(1, int(qty))
            subtotal = presente.price * qty
            total += subtotal
            count += qty
            items.append({
                'presente': presente,
                'quantity': qty,
                'subtotal': subtotal
            })
        except Exception:
            continue
    return items, total, count, cart

def check_rate_limit(request):
    ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
    cache_key = f'ratelimit_cart_{ip}'
    reqs = cache.get(cache_key, 0)
    if reqs >= 50:
        return False
    cache.set(cache_key, reqs + 1, 60)
    return True

def cart_view(request, slug):
    if not check_rate_limit(request):
        return HttpResponse("Muitas requisições. Tente novamente mais tarde.", status=429)
    evento = get_object_or_404(Evento, slug=slug)
    items, total, count, cart = get_cart_data(request, evento)
    return render(request, 'eventos/carrinho.html', {
        'evento': evento,
        'cart_items': items,
        'cart_total': total,
        'cart_count': count,
        'step': 1,
    })

def cart_add_view(request, slug):
    if not check_rate_limit(request):
        return HttpResponse("Muitas requisições. Tente novamente mais tarde.", status=429)
    if request.method != 'POST':
        return redirect('evento_publico_view', slug=slug)
    evento = get_object_or_404(Evento, slug=slug)
    presente_id = request.POST.get('presente_id')
    
    # get_object_or_404 raises Http404 (not caught by generic Exception block) when present doesn't belong to event
    presente = get_object_or_404(CasouCaseiPresente, evento=evento, id=presente_id)
    
    try:
        qty = int(request.POST.get('quantity', 1))
        qty = max(1, qty)
        
        cart_key = get_cart_session_key(slug)
        cart = request.session.get(cart_key, {})
        p_str = str(presente.id)
        cart[p_str] = cart.get(p_str, 0) + qty
        request.session[cart_key] = cart
        request.session.modified = True
        messages.success(request, f'"{presente.name}" adicionado ao carrinho!')
    except Exception:
        messages.error(request, 'Erro ao adicionar presente.')
    return redirect('cart_view', slug=slug)

def cart_remove_view(request, slug):
    if not check_rate_limit(request):
        return HttpResponse("Muitas requisições. Tente novamente mais tarde.", status=429)
    if request.method != 'POST':
        return redirect('cart_view', slug=slug)
    evento = get_object_or_404(Evento, slug=slug)
    presente_id = request.POST.get('presente_id')
    cart_key = get_cart_session_key(slug)
    cart = request.session.get(cart_key, {})
    p_str = str(presente_id)
    if p_str in cart:
        del cart[p_str]
        request.session[cart_key] = cart
        request.session.modified = True
        messages.success(request, 'Item removido do carrinho.')
    return redirect('cart_view', slug=slug)

def cart_info_view(request, slug):
    if not check_rate_limit(request):
        return HttpResponse("Muitas requisições. Tente novamente mais tarde.", status=429)
    evento = get_object_or_404(Evento, slug=slug)
    items, total, count, cart = get_cart_data(request, evento)
    if not items:
        messages.error(request, 'Seu carrinho está vazio.')
        return redirect('cart_view', slug=slug)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        message = request.POST.get('message', '').strip()

        if not name or not email or '@' not in email:
            messages.error(request, 'Preencha seu nome e um e-mail válido.')
        elif len(message) > 500:
            messages.error(request, 'A mensagem deve ter no máximo 500 caracteres.')
        else:
            request.session[f'checkout_info_{slug}'] = {
                'name': name,
                'email': email,
                'phone': phone,
                'message': message,
            }
            for item in items:
                for _ in range(item['quantity']):
                    CasouCaseiContribuicaoPresente.objects.create(
                        presente=item['presente'],
                        contributor_name=f"{name} ({email})",
                        message=message,
                        status='PENDENTE'
                    )
            request.session[get_cart_session_key(slug)] = {}
            request.session.modified = True
            messages.success(request, 'Informações registradas com sucesso!')
            return redirect('obrigado')
            
    return render(request, 'eventos/carrinho_info.html', {
        'evento': evento,
        'cart_items': items,
        'cart_total': total,
        'cart_count': count,
        'step': 2,
    })
