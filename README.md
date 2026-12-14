# 🌱 APRAFAP — Portal Institucional e Portal da Transparência
<p align="center">
  <img
    src="institucional/static/institucional/images/agricultura-familiar.jpeg"
    alt="APRAFAP - Agricultura Familiar de Picuí"
    width="100%"
  >
</p>

<div align="center">

  <h2>🚜 APRAFAP</h2>
  <p><strong>Associação dos Produtores Rurais e Agricultores Familiares de Picuí</strong></p>
  <p>🌵 Picuí – Paraíba | Brasil 🇧🇷</p>

  ![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-yellow)
  ![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
  ![Django](https://img.shields.io/badge/Django-Framework-092E20?logo=django&logoColor=white)
  ![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?logo=javascript&logoColor=black)
  ![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.x-06B6D4?logo=tailwindcss&logoColor=white)
  ![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)

</div>

---

## 📖 Sobre o Projeto

O **APRAFAP** é um sistema web institucional desenvolvido para a Associação dos Produtores Rurais e Agricultores Familiares de Picuí – PB.

O projeto tem como finalidade apresentar informações institucionais da associação e disponibilizar um **Portal da Transparência**, destinado à divulgação de informações concernentes à prestação de contas de recursos financeiros, maquinários agrícolas, implementos e equipamentos recebidos do Governo do Estado da Paraíba.

O portal busca contribuir para a transparência, organização documental e acesso público às informações da associação, considerando a Lei Federal nº 13.019/2014 e a Lei Estadual nº 12.869/2023.

## 📚 Documentação complementar

- Documentação pública no site: `/documentacao/`, com explicação das áreas, dados, publicação, permissões e tecnologia.
- [Guia do usuário](./GUIA_DO_USUARIO.md): navegação pública, solicitação de acesso e publicação de conteúdo.
- [Documentação técnica e deploy em VPS](./DOCUMENTACAO_TECNICA_E_DEPLOY_VPS.md): Docker, configuração de produção, persistência e operação.
- [Apresentação ao cliente](./APRESENTACAO_CLIENTE.html): slides navegáveis, com opção de impressão ou PDF; também acessível pela página inicial em **Ver slides de apresentação** (`/apresentacao/`).
- [Checklist de entrega](./CHECKLIST_ENTREGA.md): revisão com a associação, testes funcionais e preparação de publicação.

## 🎯 Objetivos do Sistema

- 🌱 Valorizar a agricultura familiar e os produtores rurais.
- 📢 Divulgar informações institucionais da APRAFAP.
- 💰 Disponibilizar informações sobre recursos financeiros recebidos.
- 🚜 Divulgar maquinários agrícolas, implementos e equipamentos.
- 📄 Facilitar o acesso aos documentos de prestação de contas.
- 🔎 Permitir consultas públicas às informações divulgadas.
- 🔐 Disponibilizar um painel administrativo para gerenciamento das publicações.

## ✨ Funcionalidades

### 🏠 1. Página Institucional (`/`)

- Apresentação da associação.
- História, missão e objetivos.
- Informações sobre agricultura familiar.
- Divulgação de atividades e projetos.
- Notícias e comunicados com página de leitura e compartilhamento pelo WhatsApp.
- Oportunidades para agricultores, com categoria, prazo e link de inscrição HTTPS.
- Galeria pública de atividades com imagens autorizadas e controle de publicação.
- Indicadores públicos contados somente a partir de projetos, atividades, notícias e publicações divulgados.
- Identidade visual institucional.

### 📊 2. Portal da Transparência (`/transparencia/`)

- Dashboard público com indicadores calculados a partir das publicações disponíveis.
- Gráfico de distribuição das publicações por categoria.
- Listagem de publicações oficiais.
- Consulta de recursos financeiros.
- Divulgação de maquinários agrícolas.
- Relação de implementos e equipamentos.
- Filtro por categoria.
- Pesquisa por título ou palavra-chave.
- Exibição de órgão responsável, data de recebimento e valor, quando aplicável.
- Download de documentos comprobatórios.
- Exportação para CSV respeitando os filtros selecionados.
- QR Code para abrir o site em dispositivos móveis e etiquetas com links diretos para projetos publicados.
- Assistente digital com respostas automáticas sobre a navegação no portal.

### Projetos e ações

A equipe pode cadastrar projetos, notícias, oportunidades, fotos da galeria e publicações na área de gestão em `/gestao/`. Centrais próprias permitem criar, revisar e excluir notícias, oportunidades e fotos; as centrais de publicações e projetos oferecem busca, filtros e paginação. O painel mostra indicadores, gráficos e um resumo local dos cadastros. O assistente público responde perguntas usando informações que já estão publicadas no portal, sem API externa ou geração de respostas por IA. As pessoas podem solicitar uma conta pela tela de login, mas ela permanece bloqueada até um superadministrador aprová-la. Os registros aparecem no site somente depois de publicados. Se os exemplos demonstrativos forem carregados, eles aparecem identificados como exemplos até serem substituídos por conteúdo oficial; sem exemplos ou registros oficiais, as seções mostram estados vazios.

### ⚙️ 3. Painel Administrativo (`/admin/`)

- Cadastro de publicações.
- Edição e gerenciamento de informações.
- Organização por categorias.
- Upload de documentos.
- Controle de publicações.
- Gerenciamento pelo Django Admin.

## 🖥️ Demonstração Visual do Sistema

O portal está organizado nas seguintes áreas:

| Área | Descrição |
|---|---|
| 🏠 Início | Apresentação institucional |
| 🌱 Associação | História e informações institucionais |
| 💰 Recursos | Informações financeiras |
| 🚜 Maquinários | Máquinas agrícolas recebidas |
| 🔧 Equipamentos | Implementos e equipamentos |
| 📄 Transparência | Relatórios e documentos |
| ⚙️ Administração | Gerenciamento das publicações |

## 🛠️ Tecnologias Utilizadas

<div align="center">

| Tecnologia | Aplicação |
|---|---|
| 🐍 Python | Linguagem principal |
| 🎸 Django | Framework Back-end |
| 🌐 HTML5 | Estrutura das páginas |
| 🎨 CSS3 | Estilização |
| 💨 Tailwind CSS | Interface e responsividade |
| ⚡ JavaScript | Interatividade |
| 🗄️ SQLite | Banco de dados |
| 🐘 PostgreSQL | Banco de produção |
| 🐳 Docker Compose | Aplicação e banco em containers |
| 📦 uv | Gerenciamento de dependências |
| 💻 VS Code | Ambiente de desenvolvimento |

</div>

## 🏗️ Arquitetura do Sistema

```mermaid
flowchart TD
    A["👤 Visitante"] --> B["🌐 Portal APRAFAP"]
    B --> C["🏠 Página Institucional"]
    B --> D["📊 Portal da Transparência"]
    D --> E["🔎 Pesquisa e Filtros"]
    D --> F["📄 Documentos Públicos"]

    G["🔐 Administrador"] --> H["⚙️ Django Admin"]
    H --> I["📝 Cadastro de Publicações"]
    I --> J["🗄️ Banco de Dados SQLite"]
    J --> D
```

## 📁 Estrutura do Projeto

```text
aprafap/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── institucional/
│   ├── migrations/
│   ├── static/
│   │   └── institucional/
│   │       ├── css/
│   │       └── js/
│   │
│   ├── templates/
│   │   └── institucional/
│   │       ├── home.html
│   │       └── transparencia.html
│   │
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
│
├── manage.py
├── pyproject.toml
├── uv.lock
└── README.md
```

## Como executar localmente

### 1. Clonar o repositório

```bash
git clone https://github.com/Marcosplira/aprafap.git
```

Entre na pasta:

```bash
cd aprafap
```

### 2. Instalar as dependências

Utilizando o gerenciador `uv`:

```bash
uv sync
```

### 3. Aplicar as migrações

```bash
uv run python manage.py migrate
```

### 4. Carregar exemplos demonstrativos (opcional)

Para apresentar o portal com conteúdo de exemplo, execute:

```bash
uv run python manage.py load_demo_content
```

O comando é idempotente e cadastra textos e imagens marcados como demonstrativos (`is_demo`), incluindo oito fotos de galeria e uma notícia ilustrada com imagem horizontal em proporção 16:9. Esses exemplos não entram nos indicadores, relatórios CSV ou no painel operacional. Quando houver conteúdo oficial publicado na mesma seção, os exemplos daquela seção deixam de aparecer ao público. Confira e mantenha essa identificação ao apresentar o site.

### 5. Criar uma conta para a equipe

```bash
uv run python manage.py createsuperuser
```

No ambiente local, essa conta pode acessar a área de gestão em `http://127.0.0.1:8000/gestao/`. A página de login local é `http://127.0.0.1:8000/gestao/entrar/`.

Pessoas da equipe também podem solicitar uma conta pela tela de login. A solicitação não ativa a conta; um superadministrador deve revisar e aprovar o acesso.

### 6. Iniciar o servidor

```bash
uv run python manage.py runserver
```

### 7. Acessar o sistema

**Site publicado**

| Página | Endereço |
|---|---|
| 🏠 Site institucional | [aprafap.pythonanywhere.com](https://aprafap.pythonanywhere.com/) |
| 📊 Transparência | [Portal da Transparência](https://aprafap.pythonanywhere.com/transparencia/) |
| 🎞️ Apresentação | [Slides do projeto](https://aprafap.pythonanywhere.com/apresentacao/) |

**Ambiente local** — disponível depois de iniciar o servidor com `runserver`

| Página | Endereço local |
|---|---|
| 🏠 Site institucional | http://127.0.0.1:8000/ |
| 📊 Transparência | http://127.0.0.1:8000/transparencia/ |
| 🔐 Administração | http://127.0.0.1:8000/admin/ |

## Como executar com Docker

1. Copie `.env.example` para `.env` e use os valores de exemplo somente para desenvolvimento local.
2. Inicie os containers:

   ```bash
   docker compose up --build -d
   ```

3. Crie o superadministrador:

   ```bash
   docker compose exec web uv run --no-sync python manage.py createsuperuser
   ```

4. Abra http://localhost:8000/.

O PostgreSQL e os documentos enviados ficam em volumes Docker. Consulte a [documentação técnica de deploy em VPS](./DOCUMENTACAO_TECNICA_E_DEPLOY_VPS.md) antes de publicar; não use os segredos do `.env.example` em produção.

Para VPS com domínio e DNS configurados, configure as variáveis de produção no `.env` e inicie com `docker compose --profile production up --build -d`. O perfil de produção usa Caddy para HTTPS automático; o domínio precisa resolver para a VPS e as portas 80/443 precisam estar liberadas.

## Publicação em hospedagem

O projeto pode ser publicado em um serviço compatível com Python e PostgreSQL. Para gerar uma URL temporária, crie um serviço web conectado ao repositório e use:

- **Build:** `uv sync --frozen && uv run python manage.py collectstatic --no-input && uv run python manage.py migrate`
- **Start:** `uv run gunicorn config.wsgi:application`

Configure as variáveis de ambiente no painel da hospedagem:

| Variável | Valor |
|---|---|
| `DJANGO_DEBUG` | `False` |
| `DJANGO_SECRET_KEY` | Gere um valor secreto e exclusivo no painel da hospedagem |
| `DJANGO_ALLOWED_HOSTS` | O hostname da URL fornecida pela hospedagem |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | A origem HTTPS completa, por exemplo `https://seu-site.exemplo.com` |
| `DATABASE_URL` | URL da instância PostgreSQL contratada |
| `SITE_URL` | Endereço público canônico, por exemplo `https://seu-dominio.org.br`, usado no QR Code |

Após atualizar o código e aplicar as migrações no ambiente da hospedagem, execute `python manage.py load_demo_content` uma vez se desejar exibir os exemplos demonstrativos. O comando pode ser repetido sem duplicar os registros.

O banco SQLite local não deve ser usado em produção. Configure PostgreSQL e armazenamento persistente para a pasta `media/`, pois ela recebe documentos enviados pelo painel administrativo. As rotas públicas só entregam documentos de publicações que estejam marcadas como publicadas. Execute `uv run python manage.py migrate` para aplicar as migrações, crie o usuário administrador, valide as páginas e os arquivos publicados e execute `uv run python manage.py check --deploy`.

O painel administrativo permanece disponível para manutenção. A equipe também pode usar a área de gestão personalizada. O assistente digital nas páginas públicas responde perguntas frequentes localmente; não é um modelo generativo e não envia mensagens para serviços externos.

O domínio real precisa ser confirmado pelo titular e apontado para a hospedagem antes de o site ficar acessível publicamente. Não compartilhe senhas ou chaves secretas no repositório.

## Fundamentação legal

O projeto considera como referências normativas:

- **Lei Federal nº 13.019/2014:** estabelece o regime jurídico das parcerias entre a administração pública e as organizações da sociedade civil.
- **Lei Estadual nº 12.869/2023:** legislação estadual indicada para orientar as obrigações relacionadas à transparência e divulgação das informações.

A aplicação das exigências legais deve ser observada conforme a natureza dos recursos, instrumentos e obrigações aplicáveis à associação.

## 🌵 Impacto Social

O portal pretende contribuir para:

- 🤝 Fortalecimento da associação.
- 🌱 Valorização dos agricultores familiares.
- 🚜 Divulgação dos bens recebidos.
- 📊 Transparência na utilização dos recursos.
- 📄 Organização dos documentos institucionais.
- 🌎 Acesso público às informações.

## 👨‍💻 Desenvolvimento

Projeto desenvolvido para a **APRAFAP – Associação dos Produtores Rurais e Agricultores Familiares de Picuí**, município de Picuí, Paraíba.

**Tecnologias:** Python, Django, JavaScript, HTML5, CSS3 e Tailwind CSS.

## 📄 Licença

Este projeto foi desenvolvido para fins institucionais da APRAFAP – Picuí/PB.

---

<div align="center">

  🌱 **APRAFAP — Fortalecendo a agricultura familiar!**

  🚜 Agricultura, transparência e desenvolvimento rural.

  **Picuí – Paraíba 🇧🇷**

</div>
