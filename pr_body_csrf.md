## O que / Por que
- Auditoria e verificação completa de todos os formulários POST do projeto, garantindo a presença rigorosa de `{% csrf_token %}` em cada template (`criar_casamento.html`, `painel_dashboard.html`, `site_casal.html`, `painel_login.html`, `rsvp.html`).
- Adição de testes unitários específicos em `eventos/tests_csrf_check.py` que:
  1. Renderizam cada página com formulário POST e validam a presença do token no HTML.
  2. Executam um teste de POST em `/painel/criar/` com `enforce_csrf_checks=True` e o token CSRF válido (validando a ausência de erro 403).
- 27 testes unitários passando (100% OK).

## Como testar em produção
1. Acessar `/painel/criar/` logado e submeter o formulário de criação de casamento, verificando o redirecionamento bem-sucedido sem erros 403 CSRF.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (27 testes OK)
- [x] Todos os formulários POST auditados e equipados com `{% csrf_token %}`
- [x] Teste de requisição POST com `enforce_csrf_checks=True` validado
