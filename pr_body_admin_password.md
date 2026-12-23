## O que / Por que
- Adição do campo `senha_painel` (PasswordInput) no `EventoAdmin` (`eventos/admin.py`) através de um `ModelForm` customizado.
- Garante que a senha cadastrada ou alterada pelos administradores no `/admin/` seja armazenada de forma segura utilizando hash criptográfico (`make_password`), sem nunca expor ou salvar texto puro no banco de dados.
- Ao deixar o campo em branco durante uma edição, a senha atual é mantida intacta.

## Como definir ou trocar a senha pelo /admin/
1. Acessar o Django Admin (`/admin/`).
2. Abrir ou cadastrar um `Evento`.
3. Preencher o campo **"Senha do Painel (Nova)"** com a senha desejada e salvar. O sistema aplicará o hash automaticamente.

## Riscos e Como Reverter
- **Riscos**: Nenhum risco.
- **Como reverter**: `git revert` do commit do PR.

## Checklist
- [x] Testes passando (15 testes OK)
- [x] Senha tratada com hash (`make_password`) no admin
- [x] Campo de senha protegido com widget de senha (`PasswordInput`)
