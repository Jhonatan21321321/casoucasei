## O que / Por que
- Ativação de `SOCIALACCOUNT_LOGIN_ON_GET = True` e `SOCIALACCOUNT_AUTO_SIGNUP = True` em `casoucasei/settings.py` para eliminar telas intermediárias do allauth (como o botão "Continuar" em `/accounts/google/login/` e o formulário de e-mail em `/accounts/3rdparty/signup/`).
- Atualização do `CasouCaseiSocialAccountAdapter` para autenticar automaticamente, direcionando para o painel do evento (`/<slug>/painel/`) se o usuário possui casamento, para a tela de seleção se possui múltiplos, ou para `/painel/criar/` caso contrário.
- Testes unitários passando (23 testes OK).

## Como testar em produção
1. Clicar em "Entrar com Google" na landing page, aprovar no Google e ir direto para o painel ou criação de casamento sem telas intermediárias.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (23 testes OK)
- [x] SOCIALACCOUNT_LOGIN_ON_GET e SOCIALACCOUNT_AUTO_SIGNUP ativados
- [x] Redirecionamento direto após consentimento do Google
