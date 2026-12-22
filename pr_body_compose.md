## O que / Por que
- Separação do `docker-compose.yml` de produção (contendo apenas o serviço `django` para o Portainer, sem dependência de serviços locais de banco).
- Criação do `docker-compose.dev.yml` para desenvolvimento e testes locais com o Postgres dedicado.
- Atualização do `AGENTS.md` com os comandos frequentes usando o compose de desenvolvimento (`docker-compose.dev.yml`).

## Como testar em produção
1. O deploy no Portainer utilizará o `docker-compose.yml` otimizado para produção conectado ao Supabase via `DATABASE_URL`.
2. Verificar o endpoint `/healthz` após o deploy automático.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco funcional; apenas adequação da stack do Portainer.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando localmente
- [x] Configuração limpa do docker-compose para produção
- [x] AGENTS.md atualizado
