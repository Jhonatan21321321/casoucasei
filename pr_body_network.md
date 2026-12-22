## O que / Por que
- Ajuste no `docker-compose.yml` de produção para utilizar `network_mode: bridge` (rede padrão do Docker), removendo redes customizadas e garantindo compatibilidade com o Portainer.
- Mantém a porta `2020:2020`, o bind mount de mídia (`${MEDIA_HOST_PATH}:/app/media`) e as variáveis de ambiente.

## Como testar em produção
1. Verificar o deploy da stack no Portainer.
2. Conferir o endpoint `/healthz` e o acesso à aplicação na porta 2020.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco funcional.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando localmente
- [x] docker-compose.yml atualizado com network_mode: bridge
