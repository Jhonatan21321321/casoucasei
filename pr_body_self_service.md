## O que / Por que
- Implementação do fluxo **Self-Service "Criar meu casamento"**: agora o casal pode entrar com o Google e, caso ainda não possua um casamento vinculado, é direcionado automaticamente para uma página de cadastro simplificada onde informa nome dos noivos, data e slug para criar seu evento. O sistema vincula o e-mail logado como dono do novo casamento.
- O campo de e-mails autorizados no `/admin/` (`couple_emails`) serve para adicionar co-proprietários/segundo dono.
- Manutenção rigorosa do **isolamento entre casais** (testes unitários confirmando que um casal não acessa dados do outro).
- Testes unitários passando (21 testes OK).

## Como testar em produção
1. Entrar com o Google com uma conta que não possui casamento e preencher o formulário em `/painel/criar/`.
2. Verificar a criação do evento e o redirecionamento imediato para o painel exclusivo.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (21 testes OK)
- [x] Cadastro self-service "Criar meu casamento" integrado ao login Google
- [x] Isolamento multi-casal preservado e testado
