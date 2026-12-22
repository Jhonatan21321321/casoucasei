## O que / Por que
- Estruturação inicial do projeto Django para a plataforma **casoucasei**.
- Configuração do Docker (Dockerfile multi-stage com Tailwind standalone e gunicorn ouvindo na porta 2020) e docker-compose.
- Criação dos models `Evento` e `Convidado` com manager de isolamento multi-casal (`for_evento`).
- Implementação da view e template de RSVP em `/convite/<token>/` com design mobile-first em Tailwind CSS.
- Adição do endpoint `/healthz` para healthcheck.

## Como testar em produção
1. Após o deploy automático, crie um `Evento` de teste (ex: "Ana & Bruno") e um `Convidado` vinculado a ele no Django Admin.
2. Copie a URL gerada com o token UUID do convite (`/convite/<token>/`).
3. Acesse a página no navegador (ou mobile) e teste confirmar ou recusar a presença, incluindo acompanhante se permitido.

## Riscos e Como Reverter
- **Riscos**: Criação de novas tabelas no banco (`eventos` e `convidados`). Sendo uma base inicial, não há impacto em dados legados.
- **Como reverter**: `git revert` do commit do PR ou reverter as migrations.

## Checklist
- [x] Build da imagem ok
- [x] Testes estruturados (incluindo teste de isolamento multi-casal)
- [x] Migration reversível/inicial
- [x] Mobile-first no código (Tailwind CSS)
