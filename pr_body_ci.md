## O que / Por que
- Adiciona o workflow de CI do GitHub Actions (`.github/workflows/ci.yml`).
- Job `ci` configurado para rodar em todo PR para a branch `main`.
- Inclui serviço Postgres dedicado, instalação de dependências Python, execução dos testes Django e build da imagem Docker.

## Como testar em produção
- O CI roda automaticamente em PRs abertos para a `main`.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco em código de produção (apenas automação CI).
- **Como reverter**: `git revert` do commit ou remoção do arquivo de workflow.

## Checklist
- [x] Testes passando
- [x] Workflow configurado com job `ci`, serviço Postgres e Docker build
