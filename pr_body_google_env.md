## O que / Por que
- Inclusão das variáveis `GOOGLE_CLIENT_ID` e `GOOGLE_CLIENT_SECRET` na seção `environment:` do serviço `django` no `docker-compose.yml` de produção para garantir que os valores definidos na stack do Portainer sejam repassados corretamente ao container.
- Atualização do arquivo `.env.example` com as novas variáveis.

## Como testar em produção
1. Atualizar a stack no Portainer definindo `GOOGLE_CLIENT_ID` e `GOOGLE_CLIENT_SECRET`.
2. Testar o login com Google no painel do casal (`/<slug>/painel/login/`).

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (17 testes OK)
- [x] Variáveis Google adicionadas ao docker-compose.yml de produção
- [x] Documentação em .env.example atualizada
