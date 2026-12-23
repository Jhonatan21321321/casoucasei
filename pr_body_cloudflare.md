## O que / Por que
- Configuração do Django em `casoucasei/settings.py` para operação atrás de proxy reverso / Cloudflare Tunnel (`https://casoucasei.casadigitaltech.com.br`).
- Adição de `SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')` e `USE_X_FORWARDED_HOST = True`.
- Ativação de `CSRF_COOKIE_SECURE` e `SESSION_COOKIE_SECURE` condicionalmente quando `DEBUG = False`.
- Leitura dinâmica de `CSRF_TRUSTED_ORIGINS` através da variável de ambiente `DJANGO_CSRF_TRUSTED_ORIGINS`.

## Como testar em produção
1. Acessar a aplicação via Cloudflare Tunnel (`https://casoucasei.casadigitaltech.com.br`), navegar e submeter formulários (RSVP, login, mural, presentes) sem receber erros 403 CSRF.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (15 testes OK)
- [x] Configurações de proxy e cookies seguros implementadas
- [x] CSRF_TRUSTED_ORIGINS dinâmico via env var
