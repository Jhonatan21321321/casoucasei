import urllib.request
import json
import os

token = os.environ.get("GITHUB_TOKEN")
url = "https://api.github.com/repos/Jhonatan21321321/casoucasei/pulls"
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "Content-Type": "application/json"
}
data = {
    "title": "Ampliar o menu lateral do painel e navegar sem recarregar a página (HTMX)",
    "head": "feat/menu-conta-htmx",
    "base": "main",
    "body": "O / Por que:\nAmpliação do menu lateral do painel do casal com os novos itens (Início, Site, Presentes, Confirmação de presença, Convites, Sua conta), submenus com setas e estados 'Em breve', além de página 'Sua conta' (perfil do usuário, telefone, bio, iniciais) e navegação sem recarregar com HTMX.\n\nComo testar:\n1. Fazer login no painel do casal.\n2. Navegar pelo menu lateral (Início, Site, Presentes, Confirmação de presença, Convites, Sua conta, Configurações).\n3. Verificar que a URL muda e o conteúdo é atualizado sem recarregar a página inteira.\n4. Acessar a página 'Sua conta', editar nome, telefone e bio, e salvar.\n\nRiscos e Reversão:\nMigrations reversíveis (UserProfile). Reversão via git revert ou rollback da migration."
}

req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers=headers, method="POST")
try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        print("PR_CREATED:", res.get("html_url"), "NUMBER:", res.get("number"))
except Exception as e:
    print("ERROR:", e)
    if hasattr(e, "read"):
        print(e.read().decode("utf-8"))
