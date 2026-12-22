## O que / Por que
- Implementação da **Demanda 2: Site público do casal** (`/<slug-do-evento>/`).
- Adição dos campos de data, horário, local, endereço, Google Maps, história e foto de capa no model `Evento`.
- Criação do model `CasouCaseiFotoGaleria` para gerenciar galeria de fotos com validação de tipo/tamanho.
- Atualização do `Dockerfile` para executar `migrate --noinput` automaticamente na inicialização do container.
- Criação da página pública do casal com design mobile-first (Tailwind CSS) em pt-BR.

## Como testar em produção
1. Acessar o Django Admin (`/admin/`) com uma conta de staff, criar um `Evento` com slug (ex: `ana-e-bruno`), preencher data, local, mapa, história e adicionar fotos na galeria.
2. Acessar a URL pública do evento (`/<slug>/`, ex: `/ana-e-bruno/`) e verificar todos os detalhes no celular ou desktop.

## Riscos e Como Reverter
- **Riscos**: Alterações nos models de `Evento` e nova migration versionada.
- **Como reverter**: `git revert` do commit do PR ou rollback da migration.

## Checklist
- [x] Testes passando
- [x] Migrations criadas e testadas
- [x] Mobile-first em Tailwind CSS
- [x] Migrate automático no container
