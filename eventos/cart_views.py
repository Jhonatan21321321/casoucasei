from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.core.cache import cache
from decimal import Decimal
import os
import json
import urllib.request
from .models import Evento, CasouCaseiPresente, CasouCaseiContribuicaoPresente, PedidoPresente, ItemPedido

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
            # (1) Create PedidoPresente with items, status PENDENTE, prices strictly from DB
            pedido = PedidoPresente.objects.create(
                evento=evento,
                name=name,
                email=email,
                phone=phone,
                message=message,
                total_amount=total,
                status='PENDENTE'
            )
            for item in items:
                ItemPedido.objects.create(
                    pedido=pedido,
                    presente=item['presente'],
                    quantity=item['quantity'],
                    price=item['presente'].price,
                    subtotal=item['subtotal']
                )
                # Also create CasouCaseiContribuicaoPresente for each unit
                for _ in range(item['quantity']):
                    CasouCaseiContribuicaoPresente.objects.create(
                        presente=item['presente'],
                        contributor_name=f"{name} ({email})",
                        message=message,
                        status='PENDENTE'
                    )

            request.session[f'active_pedido_id_{slug}'] = pedido.id
            request.session[get_cart_session_key(slug)] = {}
            request.session.modified = True
            return redirect('cart_pagamento_view', slug=slug)

    return render(request, 'eventos/carrinho_info.html', {
        'evento': evento,
        'cart_items': items,
        'cart_total': total,
        'cart_count': count,
        'step': 2,
    })

def cart_pagamento_view(request, slug):
    if not check_rate_limit(request):
        return HttpResponse("Muitas requisições. Tente novamente mais tarde.", status=429)
    evento = get_object_or_404(Evento, slug=slug)
    pedido_id = request.session.get(f'active_pedido_id_{slug}')
    pedido = PedidoPresente.objects.filter(id=pedido_id, evento=evento).first()
    if not pedido:
        messages.error(request, 'Nenhum pedido pendente encontrado.')
        return redirect('cart_view', slug=slug)

    if request.method == 'POST':
        api_key = os.environ.get('INFINITEPAY_API_KEY')
        handle = os.environ.get('INFINITEPAY_HANDLE')
        if not api_key:
            messages.error(request, 'Erro de configuração de pagamento (API Key).')
            return render(request, 'eventos/carrinho_pagamento.html', {'evento': evento, 'pedido': pedido, 'step': 3})

        # Generate InfinitePay Checkout / Transaction link via API
        # Using InfinitePay Checkout API endpoint
        checkout_url = "https://api.infinitepay.io/v2/checkouts" # or standard gateway
        redirect_url = request.build_absolute_uri(f'/obrigado/?e={slug}')
        webhook_url = request.build_absolute_uri('/webhooks/infinitepay/')

        payload_data = {
            "amount": int(pedido.total_amount * 100), # in cents
            "currency": "BRL",
            "reference": str(pedido.id),
            "customer": {
                "name": pedido.name,
                "email": pedido.email,
                "phone": pedido.phone or ""
            },
            "redirect_url": redirect_url,
            "webhook_url": webhook_url,
            "metadata": {
                "pedido_id": pedido.id,
                "evento_slug": slug
            }
        }

        try:
            req_data = json.dumps(payload_data).encode('utf-8')
            req = urllib.request.Request(checkout_url, data=req_data, headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }, method="POST")
            
            with urllib.request.urlopen(req, timeout=10) as resp:
                resp_json = json.loads(resp.read().decode('utf-8'))
                checkout_link = resp_json.get('url') or resp_json.get('checkout_url') or resp_json.get('data', {}).get('url')
                if checkout_link:
                    pedido.transaction_id = resp_json.get('id') or resp_json.get('transaction_id') or resp_json.get('data', {}).get('id')
                    pedido.save()
                    return redirect(checkout_link)
                else:
                    messages.error(request, 'Não foi possível gerar o link de pagamento na InfinitePay.')
        except Exception as e:
            messages.error(request, 'Falha na comunicação com a InfinitePay. Tente novamente mais tarde.')

    return render(request, 'eventos/carrinho_pagamento.html', {
        'evento': evento,
        'pedido': pedido,
        'step': 3,
    })
