## O que / Por que
- Adiciona o script `entrypoint.sh` para garantir que o comando `python manage.py migrate --noinput` seja executado automaticamente na inicialização do container antes de subir o Gunicorn.
- Atualiza o `Dockerfile` para utilizar o entrypoint.

## Como testar em produção
1. Verificar no deploy do Portainer se as migrações rodam automaticamente nos logs do container.
2. Conferir se todas as tabelas e endpoints estão operacionais.

## Riscos e Como Reverter
- **Riscos**: Execução automática de migrações no startup (padrão esperado).
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando localmente
- [x] Entrypoint configurado corretamente
- [x] Dockerfile atualizado
