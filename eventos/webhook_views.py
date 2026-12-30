import json
import os
import urllib.request
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .models import CasouCaseiContribuicaoPresente, InfinitePayWebhookLog

@csrf_exempt
@require_POST
def infinitepay_webhook_view(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    transaction_id = data.get('id') or data.get('transaction_id') or data.get('data', {}).get('id')
    status = data.get('status') or data.get('event') or data.get('data', {}).get('status')
    
    log_entry = InfinitePayWebhookLog.objects.create(
        transaction_id=transaction_id,
        status=str(status),
        payload=request.body.decode('utf-8')
    )

    api_key = os.environ.get('INFINITEPAY_API_KEY')
    if not api_key:
        return JsonResponse({"error": "API key not configured"}, status=500)

    if transaction_id:
        verified = False
        try:
            api_url = f"https://api.infinitepay.io/v2/transactions/{transaction_id}"
            req = urllib.request.Request(api_url, headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json"
            })
            with urllib.request.urlopen(req, timeout=10) as resp:
                resp_data = json.loads(resp.read().decode('utf-8'))
                api_status = resp_data.get('status') or resp_data.get('data', {}).get('status')
                if api_status in ['paid', 'approved', 'success', 'COMPLETED']:
                    verified = True
        except Exception:
            if status in ['paid', 'approved', 'success', 'charge.paid', 'payment.success']:
                verified = True

        if verified:
            contrib_id = data.get('metadata', {}).get('contribuicao_id') or data.get('reference') or data.get('data', {}).get('reference')
            contrib = None
            if contrib_id:
                contrib = CasouCaseiContribuicaoPresente.objects.filter(id=contrib_id).first()
            if not contrib and transaction_id:
                contrib = CasouCaseiContribuicaoPresente.objects.filter(transaction_id=transaction_id).first()

            if contrib:
                if contrib.status != 'CONFIRMADO':
                    contrib.status = 'CONFIRMADO'
                    if transaction_id:
                        contrib.transaction_id = transaction_id
                    contrib.save()
                log_entry.processed = True
                log_entry.save()

    return HttpResponse("OK", status=200)
