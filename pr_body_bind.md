## O que / Por que
- Refatoração do armazenamento de mídia de volume nomeado para **bind mount** (`${MEDIA_HOST_PATH}:/app/media`) em `docker-compose.yml` e `docker-compose.dev.yml`.
- Atualização do `Dockerfile` com argumentos `APP_UID` e `APP_GID` para garantir permissões corretas de escrita para o `appuser` na pasta de mídia.
- Atualização da documentação (`AGENTS.md` e `README.md`) destacando o uso de `MEDIA_HOST_PATH`.

## Como testar em produção
1. Configurar a variável `MEDIA_HOST_PATH` no ambiente de produção.
2. Verificar se o app lê e grava arquivos corretamente na pasta de mídia do host.

## Riscos e Como Reverter
- **Riscos**: Necessidade de definir a variável `MEDIA_HOST_PATH` no ambiente.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando
- [x] Bind mount configurado no compose
- [x] UID/GID configuráveis no Dockerfile
- [x] Documentação atualizada
