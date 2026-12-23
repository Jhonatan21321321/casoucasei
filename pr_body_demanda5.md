## O que / Por que
- Implementação da **Demanda 5: Lista de presentes com Pix**.
- Cadastro de presentes pelos noivos (nome, valor, foto, chave Pix opcional) e chave Pix global no evento.
- Exibição da lista de presentes na página pública do casal (`/<slug>/`) com modal interativo de Pix (QR code simulado / chave Pix com botão "Copiar e Colar").
- Sinalização de pagamento ("já paguei") com recado opcional pelos convidados.
- Painel do casal (`/<slug>/painel/`) para configuração da chave Pix e confirmação/moderação do recebimento dos presentes.
- Testes unitários completos cobrindo exibição, sinalização de pagamento e confirmação pelo casal (15 testes OK).

## Como testar em produção
1. Cadastrar a chave Pix global e presentes no Django Admin ou no painel do casal.
2. Acessar a página pública (`/<slug>/`), clicar em "Presentear via Pix", testar copiar chave e sinalizar "já paguei".
3. Acessar o painel do casal e confirmar o recebimento do presente.

## Riscos e Como Reverter
- **Riscos**: Novos models `CasouCaseiPresente` e `CasouCaseiContribuicaoPresente`, além de campos Pix no model `Evento` (migrations versionadas).
- **Como reverter**: `git revert` do commit do PR ou rollback das migrations.

## Checklist
- [x] Testes passando (15 testes OK)
- [x] Chave Pix e cópia rápida implementadas
- [x] Moderação de presentes no painel
- [x] Mobile-first em Tailwind CSS
