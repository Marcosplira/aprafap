# Documentação técnica e deploy em VPS

## Visão geral

- **Aplicação:** Django 6.1, Python 3.12.
- **Banco local:** SQLite para desenvolvimento sem Docker.
- **Banco recomendado em produção:** PostgreSQL.
- **Servidor WSGI:** Gunicorn.
- **Arquivos estáticos:** WhiteNoise.
- **Uploads:** documentos em `MEDIA_ROOT`, persistido no volume Docker `media_data`.
- **Downloads públicos:** documentos são entregues por rotas Django que verificam se a publicação está publicada e baixados como anexo.
- **Projetos:** a central da equipe oferece pesquisa, filtros, paginação e etiquetas QR para projetos publicados. A página pública de detalhes e o QR verificam o estado publicado antes de exibir ou apontar para o registro.
- **Agenda da gestão:** o painel destaca projetos com início futuro ou data final ainda vigente, usando as datas locais configuradas pelo Django.
- **Conteúdo institucional:** notícias, oportunidades e fotos da galeria têm cadastros separados, rascunho/publicação, controles de equipe e rotas públicas que não mostram rascunhos. Uploads de imagem aceitam JPG, PNG e WebP até 5 MB; links de oportunidade devem usar HTTPS.
- **Proteção de imagem:** imagens de notícias e galeria são servidas por rotas Django condicionadas a registros publicados, não por uma rota pública geral de mídia em produção.
- **Assistente público:** respostas locais usam títulos e resumos de conteúdos públicos carregados da base de dados; não há integração com serviço generativo externo.
- **Serviços Docker:** aplicação web, banco PostgreSQL e, no perfil de produção, proxy Caddy com HTTPS automático. O PostgreSQL e o Gunicorn não publicam portas diretamente na internet.

O fluxo de contas da equipe exige aprovação. O cadastro público cria uma conta inativa e sem privilégios; um superadministrador autenticado pode aprovar a solicitação. A aprovação concede `is_active` e `is_staff`, nunca `is_superuser`. Solicitações podem ser recusadas e removidas por um superadministrador. O envio de e-mail de confirmação ou de recuperação de senha não está configurado.

## Executar com Docker Compose

Requisitos: Docker Engine e Docker Compose v2.

1. Copie `.env.example` para `.env` e substitua os valores demonstrativos:

   ```sh
   cp .env.example .env
   ```

   Em PowerShell, use `Copy-Item .env.example .env`.

2. Para desenvolvimento local, deixe `DJANGO_DEBUG=true`, use `http://localhost:8000` em `SITE_URL` e mantenha as origens e hosts de localhost. Não use as credenciais de exemplo em um servidor público.
3. Construa e inicie os serviços:

   ```sh
   docker compose up --build -d
   docker compose logs -f web
   ```

   O serviço web aguarda a disponibilidade do PostgreSQL, aplica as migrações e inicia o Gunicorn. A aplicação fica acessível em `http://localhost:8000`.
4. Crie o primeiro superadministrador:

   ```sh
   docker compose exec web uv run --no-sync python manage.py createsuperuser
   ```

5. Para parar os serviços sem apagar o banco ou os documentos:

   ```sh
   docker compose down
   ```

Os dados do PostgreSQL e os arquivos enviados ficam em volumes nomeados. `docker compose down -v` apaga esses volumes e os dados; não use esse comando para uma instalação que contenha dados que devam ser mantidos.

## Publicar em uma VPS

### 1. Preparar o servidor

- Use uma VPS Linux mantida e atualizada, com Docker Engine e Compose v2.
- Configure o registro DNS `A` do domínio real para o IPv4 público da VPS. Configure também `AAAA` somente se a VPS tiver IPv6 público funcionando.
- Libere as portas TCP `80` e `443` no firewall da VPS e no provedor. A porta `443/udp` é opcional para HTTP/3.
- Clone o repositório em um diretório restrito da VPS.
- O perfil `production` inicia o Caddy como proxy reverso, solicita e renova certificados HTTPS automaticamente e encaminha tráfego para o container web. Não instale outro serviço ocupando as portas `80` ou `443`.
- O Gunicorn continua restrito a `127.0.0.1`; o PostgreSQL não tem porta publicada.

### 2. Configurar segredos e endereços

Crie `.env` na VPS, usando `.env.example` como referência. O arquivo `.env` está ignorado pelo Git e não deve ser enviado ao repositório. Configure valores próprios e fortes:

| Variável | Configuração de produção |
|---|---|
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Banco e credenciais exclusivos desta instalação |
| `DATABASE_URL` | URL PostgreSQL acessível pelo serviço `web`, com os mesmos dados |
| `DJANGO_DEBUG` | `false` |
| `DJANGO_SECRET_KEY` | Chave aleatória, exclusiva e guardada fora do repositório |
| `DJANGO_ALLOWED_HOSTS` | Domínio e hostname usados para acessar o site, sem protocolo |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Origem HTTPS completa, por exemplo `https://portal.exemplo.org.br` |
| `DJANGO_SECURE_SSL_REDIRECT` | `true` quando o HTTPS do proxy estiver corretamente configurado |
| `DJANGO_SECURE_HSTS_SECONDS` | Configure somente após validar HTTPS em todos os acessos |
| `SITE_DOMAIN` | Domínio público sem protocolo, usado pelo Caddy para servir o site e emitir o certificado |
| `SITE_URL` | URL canônica HTTPS do site; também define o destino do QR Code |
| `WEB_PORT` | Porta local do Gunicorn; normalmente `8000` |

Se a senha do PostgreSQL contiver caracteres especiais, codifique-os corretamente na URL `DATABASE_URL`. Restrinja as permissões do `.env` no servidor.

### 3. Construir e iniciar

```sh
docker compose --profile production up --build -d
docker compose ps
docker compose logs --tail=100 web
docker compose logs --tail=100 caddy
```

O entrypoint do container aplica migrações antes de iniciar o Gunicorn. Use uma única instância de `web` com esse fluxo automático; para escalar, retire a migração do entrypoint e aplique-a uma única vez como etapa controlada de deploy. O Caddy só consegue emitir o certificado quando o domínio real já resolve para a VPS e as portas necessárias estão acessíveis.

Crie o superadministrador inicial:

```sh
docker compose exec web uv run --no-sync python manage.py createsuperuser
```

Depois, teste `https://<SITE_DOMAIN>/`, o login da equipe, o Portal da Transparência, os arquivos públicos e a leitura do QR Code. O domínio só estará disponível quando o DNS, o firewall, a VPS e as variáveis estiverem configurados pelo titular.

## Atualizações e dados persistentes

1. Faça backup do PostgreSQL e do volume `media_data`.
2. Atualize o checkout para a versão aprovada.
3. Execute `docker compose up --build -d`.
4. Confira `docker compose logs web` e teste as rotas públicas e restritas.
5. Mantenha uma política de backup e teste a restauração. Volumes Docker não substituem backups externos.

O projeto não inclui um serviço de envio de e-mail. A aprovação de contas ocorre pelo painel da gestão e deve ser feita por um superadministrador de confiança.

## Execução local sem Docker

Consulte as instruções do [README](./README.md). Em resumo: `uv sync`, `uv run python manage.py migrate`, `uv run python manage.py createsuperuser` e `uv run python manage.py runserver`.

## Segurança operacional

- Nunca publique `.env`, chaves, senhas, dumps de banco ou documentos privados.
- Use HTTPS, atualize sistema operacional e imagens Docker e mantenha backups protegidos.
- Não habilite `DJANGO_DEBUG` em produção.
- Restrinja acessos SSH, portas e permissões da VPS.
- Revise documentos e dados pessoais antes de publicá-los no Portal da Transparência.
- Confirme autorização para publicar fotos, e valide prazo e link de origem de cada oportunidade.
- O cadastro público cria somente solicitações pendentes; valide a identidade e a autorização da pessoa antes de aprovar.
