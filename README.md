# CasouCasei

Plataforma multi-casal de sites de casamento desenvolvida em Django (templates + HTMX), Tailwind CSS (CLI standalone), Postgres (Supabase) e Docker.

## Volume de Mídia (IMPORTANTE)
- As imagens e arquivos enviados ficam armazenados no volume Docker persistente **`casoucasei_media_data`** montado em `/app/media`.
- **Nunca apagar esse volume nem usar `down -v` ou comandos que removam volumes**, pois isso apagará permanentemente todas as fotos e arquivos de mídia dos casais!
