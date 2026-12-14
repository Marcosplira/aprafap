# Guia do usuário — Portal APRAFAP

Este guia explica como consultar o portal público e como a equipe autorizada publica informações.

## Para visitantes

1. Abra a página inicial para conhecer a associação e as atividades divulgadas.
2. Em **Projetos e ações**, consulte as iniciativas que a equipe publicou.
3. Use **Transparência** para pesquisar publicações, filtrar categorias e abrir documentos disponibilizados.
4. Use os botões de exportação para baixar os registros públicos em CSV. O arquivo pode ser aberto em uma planilha.
5. Para abrir o portal no celular, leia o QR Code com a câmera do aparelho.
6. O assistente digital ajuda com perguntas frequentes e atalhos de navegação. Ele usa respostas locais predefinidas; não é uma IA generativa e não envia mensagens a serviços externos.

O comando `python manage.py load_demo_content` pode carregar textos e oito fotografias marcados no banco como **Exemplo demonstrativo** (`is_demo`), além de uma notícia ilustrada com imagem horizontal. Eles servem apenas como prévia: não representam iniciativas, notícias, oportunidades ou atividades oficiais, não entram nos indicadores ou nas exportações e não são apresentados pelo assistente como informações oficiais. Quando a equipe publica conteúdo real em uma seção, os exemplos daquela seção deixam de aparecer ao público. A equipe autorizada gerencia somente os registros oficiais pela área de gestão.

## Solicitar acesso para a equipe

1. Na página inicial, use o botão **Área da equipe** no menu superior ou abra `/gestao/entrar/`.
2. Selecione **Solicitar login e senha da equipe**.
3. Informe nome, e-mail, nome de usuário e uma senha.
4. Aguarde a análise de um superadministrador da associação. O envio do formulário não ativa a conta nem permite entrar na gestão.
5. Depois da aprovação, acesse `/gestao/entrar/` com o nome de usuário e a senha escolhidos.

Se a conta não for aprovada, entre em contato com a associação para esclarecer a solicitação.

## Cadastrar projetos e ações

1. Entre na área da equipe.
2. No painel, escolha **Novo projeto ou ação**.
3. Informe título, tipo, resumo, descrição e datas disponíveis.
4. Salve como rascunho para revisar antes de divulgar. Marque **Publicado** somente quando as informações estiverem conferidas.
5. O registro publicado aparece na página inicial e passa a integrar a exportação de projetos e ações.

## Gerenciar projetos e imprimir QR codes

1. No painel, abra **Gerenciar projetos** para consultar todos os projetos e ações.
2. Pesquise pelo nome ou descrição e filtre por situação ou tipo.
3. Use os botões de ação para visualizar um registro publicado no site, editar ou excluir um cadastro.
4. Selecione **Imprimir QR publicados** para gerar etiquetas das iniciativas publicadas. Cada QR abre a página pública com os detalhes do projeto ou ação.
5. Na tela de etiquetas, escolha **Imprimir etiquetas**. Nas opções do navegador, também é possível salvar a folha como PDF.

Rascunhos não recebem etiquetas públicas e não podem ser acessados pelo link de detalhes.

## Cadastrar uma publicação de transparência

1. No painel, escolha **Nova publicação**.
2. Selecione a categoria e preencha título e descrição.
3. Informe valor, data, órgão responsável e documento apenas quando forem aplicáveis e confirmados.
4. Salve como rascunho para revisão. Marque **Publicado** somente depois da conferência.
5. A publicação fica disponível no Portal da Transparência e na página inicial após ser publicada. O documento é baixado somente quando o registro está publicado; arquivos de rascunhos não são servidos pelo portal público.

## Gerenciar publicações existentes

1. Entre pelo botão **Área da equipe** na página inicial e faça login.
2. No topo do painel, escolha **Gerenciar publicações** ou, na seção de publicações recentes, use **Buscar e gerenciar todas as publicações**.
3. Pesquise pelo título, descrição ou órgão responsável.
4. Use os filtros de situação e categoria; a lista permite avançar entre páginas.
5. Os botões de ação permitem abrir a publicação no portal, editar ou excluir o registro. A exclusão pede confirmação.

## Publicar notícias, oportunidades e fotos

1. Entre na área da equipe e abra **Notícias, oportunidades e galeria** no topo do painel.
2. Escolha **Nova notícia**, **Nova oportunidade** ou **Adicionar foto**.
3. Use textos e informações confirmados pela associação. Para oportunidades, revise o prazo e informe somente o link oficial em HTTPS.
4. Para fotos, confirme a autorização de divulgação das pessoas retratadas; imagens JPG, PNG e WebP são aceitas até 5 MB.
5. Salve como rascunho para revisar ou marque como publicado para exibir na página inicial. Notícias podem ser compartilhadas pelo WhatsApp; oportunidades com prazo vencido deixam de aparecer na listagem pública.
6. Edite ou exclua registros na central de conteúdo. A exclusão pede confirmação e remove o cadastro.

## Usar o painel de resumo da gestão

Ao entrar em `/gestao/`, a equipe encontra indicadores atualizados a partir dos cadastros existentes:

- total de publicações, projetos/ações, itens publicados e rascunhos;
- documentos anexados e soma dos valores informados em publicações publicadas;
- gráficos por situação, categoria de publicação e tipo de projeto/ação;
- notícias, oportunidades e galeria de fotos cadastradas pela equipe;
- agenda com projetos e ações de início futuro ou período ativo, com atalho para revisão;
- um resumo automático com contagens, categorias e tipos mais frequentes, valores informados e recomendações de revisão;
- O assistente digital explica o resumo e oferece atalhos para criar cadastros. Na página pública, pode localizar notícias, oportunidades, projetos e publicações já divulgados. As respostas seguem regras locais; não são geradas por IA e não são enviadas a serviços externos.

Os gráficos incluem rascunhos, exceto quando o indicador disser que considera somente itens publicados. A soma de valores é apenas a soma dos valores informados em publicações marcadas como publicadas; não representa saldo bancário. O resumo e as recomendações são calculados localmente por regras e métricas, não usam IA generativa e não enviam os dados do painel a serviços externos.

## Revisar ou corrigir informações

No painel, use as listas de publicações e projetos/ações para abrir, visualizar, editar ou excluir registros. Uma informação marcada como rascunho não é exibida nas páginas públicas. Antes de publicar documentos, confirme se podem ser divulgados e se não contêm dados pessoais que devam permanecer protegidos.

## Dúvidas de acesso

- **Esqueci a senha:** solicite ajuda ao administrador da associação. A recuperação por e-mail não está configurada neste projeto.
- **Solicitei acesso e ainda não consigo entrar:** aguarde a aprovação; somente o administrador pode liberar a conta.
- **Não vejo um projeto ou documento:** confira se a equipe cadastrou e marcou o registro como publicado.
