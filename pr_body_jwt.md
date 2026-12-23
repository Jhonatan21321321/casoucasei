## O que / Por que
- Adição de `django-allauth[socialaccount]` e `PyJWT[crypto]` no arquivo `requirements.txt` para suprir a dependência ausente (`ModuleNotFoundError: No module named 'jwt'`) no callback do login social do Google.
- Adição de testes unitários confirmando a importação bem-sucedida de `jwt` (PyJWT) e do provedor Google do allauth (19 testes OK).

## Como testar em produção
1. Após o deploy, acesse `/<slug>/painel/login/`, clique em "Entrar com o Google" e complete o fluxo OAuth de autenticação e callback sem erros 500.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (19 testes OK)
- [x] Dependência PyJWT e socialaccount incluídas no requirements.txt
- [x] Teste unitário cobrindo importações jwt e allauth google
