## O que / Por que
- Implementação da **Demanda 3: Painel do Casal**.
- Login dedicado do casal (`/<slug>/painel/login/`) com hash de senha seguro e sessão isolada (separado do `/admin/`).
- Dashboard do casal (`/<slug>/painel/`) exibindo resumo estatístico (confirmados, recusados, pendentes e total).
- Listagem de convidados com filtro por status e exportação em formato CSV (`/<slug>/painel/convidados/csv/`).
- Testes unitários rigorosos cobrindo autenticação, isolamento multi-casal e exportação CSV.

## Como testar em produção
1. Acessar o Django Admin (`/admin/`), cadastrar a senha (PIN) do painel em um `Evento`.
2. Acessar `/<slug>/painel/login/`, digitar a senha e testar as estatísticas, filtros e exportação de CSV.
3. Certificar-se de que um casal não consegue acessar os dados de outro.

## Riscos e Como Reverter
- **Riscos**: Novo campo `couple_pin` no model `Evento` (migration versionada).
- **Como reverter**: `git revert` do commit do PR ou rollback da migration.

## Checklist
- [x] Testes passando (8 testes OK)
- [x] Login isolado do /admin/
- [x] Filtro e exportação CSV
- [x] Isolamento estrito entre casais
- [x] Mobile-first em Tailwind CSS
