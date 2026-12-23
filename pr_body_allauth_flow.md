## O que / Por que
- Configuração de `EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'` para evitar `ConnectionRefusedError` em fluxos de e-mail do allauth.
- Desativação do login por código (`ACCOUNT_LOGIN_BY_CODE_ENABLED = False`) e bloqueio de cadastro aberto (`ACCOUNT_ALLOW_REGISTRATION = False`).
- Garantia de que o `CasouCaseiSocialAccountAdapter` valida o e-mail do Google contra os eventos cadastrados (`couple_emails` / `couple_email`), criando/vinculando o usuário e redirecionando automaticamente para `/<slug>/painel/` do evento correspondente, ou exibindo mensagem clara em caso de e-mail não autorizado.
- Testes unitários passando (19 testes OK).

## Como testar em produção
1. Tentar login com Google com e-mail autorizado ou não autorizado e verificar o comportamento correto.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (19 testes OK)
- [x] Email backend configurado para console
- [x] Login por código desativado
- [x] SocialAccountAdapter validando e-mail e redirecionando para o painel do casal
