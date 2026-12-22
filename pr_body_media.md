## O que / Por que
- Configuração de persistência de mídia com o volume Docker `casoucasei_media_data` montado em `/app/media`.
- Definição de `name: casoucasei`, `container_name: casoucasei-django` e garantia de permissões de escrita para `appuser`.
- Configuração de `MEDIA_URL` e `MEDIA_ROOT` no Django, servindo arquivos de mídia adequadamente.
- Adição de teste unitário para validar gravação e leitura em `MEDIA_ROOT`.
- Documentação no `AGENTS.md` e `README.md` destacando que o volume de mídia **nunca deve ser apagado** (`down -v` proibido para volumes).

## Como testar em produção
1. Após o deploy, fazer upload de arquivo/imagem (ou verificar via admin/teste) garantindo que o diretório `/app/media` persistirá no volume `casoucasei_media_data`.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco em dados existentes (criação de volume externo persistente).
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando
- [x] Volume configurado e permissões garantidas para `appuser`
- [x] Documentação atualizada (AGENTS.md e README.md)
