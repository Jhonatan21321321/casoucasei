## O que / Por que
- Correção do bug de loop de redirecionamento ao acessar `/painel/criar/` sem estar autenticado: configuração de `LOGIN_URL = '/accounts/google/login/'` em `casoucasei/settings.py` para que o `@login_required` redirecione corretamente para o fluxo do Google anexando o parâmetro `next`.
- Adição de logging robusto para segurança e depuração de requisições (`django.request`, `django.security.csrf`) para rastrear com precisão qualquer erro 403 CSRF nos submissões POST de `/painel/criar/`.
- Adição de testes unitários específicos cobrindo o redirecionamento sem loop para usuários deslogados e a criação bem-sucedida de casamento via POST autenticado (25 testes OK).

## Como testar em produção
1. Acessar `/painel/criar/` sem estar logado e verificar o redirecionamento direto para o login do Google com retorno garantido após a autenticação.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (25 testes OK)
- [x] LOGIN_URL configurado para evitar loops de redirecionamento
- [x] Logging de CSRF e requisições ativado para rastreamento de 403
- [x] Teste unitário de fluxo de criação com sucesso
