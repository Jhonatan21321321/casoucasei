## O que / Por que
- Implementação da **Demanda 4: Mural de mensagens**.
- Formulário na página pública do casal (`/<slug>/`) para envio de recados (nome + mensagem com limite de 500 caracteres).
- Proteção anti-spam via honeypot (campo oculto `website`).
- Moderação pelo painel do casal (`/<slug>/painel/`): recados chegam como `PENDENTE`, e o casal pode aprovar ou remover.
- Apenas mensagens com status `APROVADO` aparecem no site público.
- Testes unitários completos cobrindo envio, proteção anti-spam, exibição condicional e moderação no painel (12 testes OK).

## Como testar em produção
1. Acessar a página pública de um casamento (`/<slug>/`), preencher o formulário do mural de recados e enviar.
2. Verificar que a mensagem não aparece imediatamente (fica pendente).
3. Acessar o painel do casal (`/<slug>/painel/`), aprovar a mensagem e verificar que ela passa a aparecer no site público.

## Riscos e Como Reverter
- **Riscos**: Novo model `CasouCaseiMensagem` (migration versionada).
- **Como reverter**: `git revert` do commit do PR ou rollback da migration.

## Checklist
- [x] Testes passando (12 testes OK)
- [x] Proteção anti-spam por honeypot
- [x] Moderação no painel do casal
- [x] Mobile-first em Tailwind CSS
