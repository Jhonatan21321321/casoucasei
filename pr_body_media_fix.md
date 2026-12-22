## O que / Por que
- (1) Configuração explícita e dinâmica em `casoucasei/urls.py` para servir arquivos de `MEDIA_ROOT` em `/media/` mesmo quando `DEBUG=False` (produção).
- (2) Criação do template `templates/404.html` simples e livre de dependências externas para evitar erro 500 em páginas não encontradas.
- (3) Garantia de que fotos de capa e galeria são exibidas corretamente na página pública do casal (`/<slug>/`).
- (4) Adição de teste unitário (`MediaServingAnd404TestCase`) validando requisição GET em imagem de mídia (retornando 200) e página 404.

## Como testar em produção
1. Acessar uma URL inexistente e verificar a renderização correta da página 404.
2. Acessar uma imagem de mídia em `/media/...` e verificar o status 200.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando
- [x] Rota de mídia dinâmica configurada
- [x] Template 404 criado
