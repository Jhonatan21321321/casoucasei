## O que / Por que
- Adição da lista de recados pendentes no **Painel do Casal** (`/<slug>/painel/`) com botões diretos de **Aprovar** e **Remover**.
- Adição da action em lote **"Aprovar mensagens selecionadas"** no Django Admin para maior facilidade no gerenciamento dos noivos/administradores.
- Correção e restauração das rotas em `casoucasei/urls.py` (incluindo homepage, eventos e convidados).
- Todos os testes unitários passando (15 testes OK).

## Como testar em produção
1. Enviar um recado no mural de um casamento e verificar que ele aparece como pendente no painel do casal.
2. Clicar em "Aprovar" no painel e verificar que o recado passa a ser exibido no site público.
3. Testar a action de aprovação em lote no Django Admin (`/admin/`).

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (15 testes OK)
- [x] Botões de Aprovar e Remover no painel do casal
- [x] Action "Aprovar selecionados" no Django Admin
- [x] Mobile-first em Tailwind CSS
