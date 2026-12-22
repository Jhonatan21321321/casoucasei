# CasouCasei

Plataforma multi-casal de sites de casamento desenvolvida em Django (templates + HTMX), Tailwind CSS (CLI standalone), Postgres (Supabase) e Docker.

## Bind Mount de Mídia (IMPORTANTE)
- As imagens e arquivos enviados ficam armazenados no host na pasta definida pela variável **`MEDIA_HOST_PATH`** (montada via bind mount em `/app/media`).
- **Nunca apagar essa pasta no host nem remover o bind mount**, pois isso apagará permanentemente todas as fotos e arquivos de mídia dos casais!
- O Dockerfile utiliza argumentos `APP_UID` e `APP_GID` para garantir que o usuário `appuser` tenha permissão de escrita correta na pasta de mídia.
