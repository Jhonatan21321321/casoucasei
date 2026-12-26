## O que / Por que
- Configuração detalhada de `LOGGING` em `casoucasei/settings.py` para capturar erros em `django.request`, `django.security` e `allauth` em nível `ERROR` com traceback completo para o console (stdout/stderr).
- Atualização do `entrypoint.sh` para iniciar o Gunicorn com `--access-logfile -` e `--error-logfile -`.
- Facilita a inspeção de erros 500 no callback de login social do Google nos logs do container.

## Como testar em produção
1. Verificar os logs do container após tentar o login social do Google.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (16 testes OK)
- [x] Logging configurado para console (ERROR)
- [x] Gunicorn com logs de acesso e erro habilitados
