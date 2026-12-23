## O que / Por que
- Implementação do fluxo completo de login social com Google através de um `SocialAccountAdapter` customizado (`CasouCaseiSocialAccountAdapter`).
- Adição do campo `couple_emails` no model `Evento` (gerenciável pelo `/admin/`), permitindo cadastrar múltiplos e-mails autorizados por casamento.
- Restrição de acesso estrita: se o e-mail do Google autenticado pertencer a um evento autorizado, o usuário é logado e redirecionado automaticamente para o painel daquele evento (`/<slug>/painel/`). Caso contrário, é impedido e recebe uma mensagem clara de e-mail não vinculado.
- Desativação do cadastro livre (`ACCOUNT_ALLOW_REGISTRATION = False`).
- Testes unitários completos cobrindo o adapter e isolamento multi-casal (19 testes OK).

## Como testar em produção
1. Cadastrar os e-mails autorizados do casal no `/admin/` no campo correspondente do Evento.
2. Acessar `/<slug>/painel/login/`, clicar em "Entrar com o Google" e verificar o acesso exclusivo ao painel do respectivo casamento.

## Riscos e Como Reverter
- **Riscos**: Novo campo `couple_emails` e migração versionada.
- **Como reverter**: `git revert` do commit do PR ou rollback da migration.

## Checklist
- [x] Testes passando (19 testes OK)
- [x] SocialAccountAdapter restringe e redireciona para o painel do evento correto
- [x] Mensagem clara para e-mails não autorizados
- [x] Desativação de cadastro aberto
