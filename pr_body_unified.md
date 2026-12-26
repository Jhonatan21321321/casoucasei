## O que / Por que
- Unificação do fluxo de entrada do casal através da página inicial (`/`), exibindo dinamicamente opções para logar com Google, criar um novo casamento, acessar painel(éis) existentes ou sair.
- Implementação da view de seleção de casamento quando o e-mail possui múltiplos eventos vinculados.
- Implementação do logout universal (`universal_logout` / `/accounts/logout/`), que encerra a sessão Allauth e as flags de painel, redirecionando para `/`.
- Ocultação e redirecionamento de telas nativas do allauth (`/accounts/login/`, `/accounts/signup/`, etc.) e desativação de login por código e cadastro aberto.
- Isolamento estrito entre casais validado por testes unitários (23 testes OK).

## Como testar em produção
1. Acessar a página inicial (`/`), clicar em "Entrar com o Google" ou "Criar meu casamento".
2. Testar o botão "Sair" em qualquer tela autenticada para confirmar o redirecionamento para a home.
3. Certificar-se de que o /admin/ está isolado para equipe staff.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (23 testes OK)
- [x] Landing page com botões dinâmicos de autenticação
- [x] Logout unificado funcional
- [x] Telas padrão do allauth ocultadas/redirecionadas
