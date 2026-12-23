## O que / Por que
- Integração do **login social com Google** no painel do casal utilizando a biblioteca `django-allauth`.
- Mantém a senha do evento (`couple_pin`) como método alternativo de acesso.
- Configuração das credenciais via variáveis de ambiente `GOOGLE_CLIENT_ID` e `GOOGLE_CLIENT_SECRET`.
- **Regra de Isolamento Multi-Casal**: Ao autenticar via Google, o usuário só possui acesso ao painel do evento cujo `couple_email` corresponda exatamente ao seu e-mail do Google (vínculo feito pelo `/admin/`). Caso contrário, é redirecionado para o login.
- Adição de testes unitários de isolamento multi-casal para o login Google (17 testes OK).

## Como testar em produção
1. Configurar as credenciais do Google OAuth no ambiente e no Django Admin vincular o `couple_email` do evento.
2. Acessar `/<slug>/painel/login/`, clicar em "Entrar com o Google" e verificar o acesso restrito ao próprio evento.

## Riscos e Como Reverter
- **Riscos**: Novo campo `couple_email` no model `Evento` e migração versionada.
- **Como reverter**: `git revert` do commit do PR ou rollback da migration.

## Checklist
- [x] Testes passando (17 testes OK)
- [x] Login com Google integrado via django-allauth
- [x] Isolamento estrito entre casais por e-mail no painel
- [x] Senha do evento mantida como alternativa
