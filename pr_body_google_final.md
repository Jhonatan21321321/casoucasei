## O que / Por que
- Implementação do fluxo final de login com Google para evitar erros 401/500 no callback e garantir redirecionamento correto para o painel do evento.
- Campo `couple_emails` em `Evento` (gerenciável no `/admin/`) para autorizar múltiplos e-mails Google do casal.
- `CasouCaseiSocialAccountAdapter` atualizado para validar e-mails e redirecionar direto para `/<slug>/painel/`.
- Página amigável em `templates/eventos/nao_vinculado.html` exibida quando o e-mail Google não está associado a nenhum casamento.
- Desativação completa do cadastro aberto (`ACCOUNT_ALLOW_REGISTRATION = False`), login por código (`ACCOUNT_LOGIN_BY_CODE_ENABLED = False`) e redirecionamento de rotas genéricas `/accounts/login/` e `/accounts/signup/`.
- Proteção anti-duplo clique no botão "Entrar com o Google" no template de login do painel para evitar múltiplos requests em sequência.
- Testes unitários de isolamento multi-casal e callback passando (19 testes OK).

## Como testar em produção
1. Configurar os e-mails autorizados do casal no `/admin/`.
2. Acessar `/<slug>/painel/login/`, clicar em "Entrar com o Google" e verificar o fluxo completo de autenticação e redirecionamento.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (19 testes OK)
- [x] Página amigável para e-mail não vinculado
- [x] Rotas /accounts/login/ e /accounts/signup/ redirecionadas
- [x] Prevenção de múltiplos cliques no botão do Google
