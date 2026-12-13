# Checklist de entrega — Portal APRAFAP

Este checklist ajuda a validar o portal com a associação antes da publicação e da entrega definitiva.

## Materiais para apresentar

- [ ] Abrir `APRESENTACAO_CLIENTE.html` no navegador.
- [ ] Abrir os slides pelo botão **Ver slides de apresentação** na página inicial.
- [ ] Usar as setas do teclado ou os botões para navegar pelos slides.
- [ ] Para criar uma cópia em PDF, escolher **Imprimir / PDF** e salvar em formato paisagem.
- [ ] Explicar que exemplos demonstrativos não são dados oficiais.

## Revisão com a associação

- [ ] Confirmar nome, identidade visual, textos institucionais e contatos.
- [ ] Confirmar quais projetos, ações, valores e documentos podem ser publicados.
- [ ] Revisar datas, descrições, categorias e arquivos antes de publicar.
- [ ] Confirmar o conteúdo e as permissões de cada conta da equipe.
- [ ] Treinar a equipe para cadastrar, revisar, publicar e corrigir registros.

## Testes funcionais antes da entrega

- [ ] Abrir a página inicial e navegar para transparência, documentação e projetos.
- [ ] Pesquisar e filtrar publicações; baixar o CSV e conferir seus dados.
- [ ] Criar um rascunho e confirmar que ele não aparece publicamente.
- [ ] Publicar um projeto de teste aprovado, abrir seus detalhes e testar o QR code.
- [ ] Imprimir as etiquetas e verificar a leitura do QR em um celular.
- [ ] Cadastrar uma notícia, compartilhar pelo WhatsApp e conferir a página pública.
- [ ] Cadastrar uma oportunidade com link HTTPS e confirmar ocultação depois do prazo.
- [ ] Enviar uma foto autorizada e verificar que rascunhos não são servidos publicamente.
- [ ] Confirmar que contas sem permissão não acessam a gestão.
- [ ] Confirmar que os documentos publicados baixam e que registros sem arquivo retornam página não encontrada.
- [ ] Remover ou substituir dados de teste somente após confirmar o ambiente e o registro com o responsável.

## Publicação em domínio próprio

- [ ] Obter domínio e endereço IP público da VPS fornecidos pelo titular.
- [ ] Configurar DNS e firewall, liberando HTTPS e HTTP para emissão/renovação do certificado.
- [ ] Criar `.env` na VPS com chave secreta, senha PostgreSQL e domínios reais; não enviar o arquivo ao Git.
- [ ] Definir `DJANGO_DEBUG=false`, hosts e origens CSRF corretos e `SITE_URL` HTTPS.
- [ ] Implantar com Docker Compose e validar HTTPS, login, documentos, exportações e QR codes.
- [ ] Criar o superadministrador inicial e entregar credenciais por canal seguro.
- [ ] Configurar backups do banco e dos documentos enviados e combinar quem os mantém.

## Status conhecido deste repositório

- Nesta revisão, os 34 testes automatizados passaram; `manage.py check` e a verificação de migrações também passaram.
- `manage.py check --deploy` executado no ambiente local de desenvolvimento mostra avisos esperados para `DEBUG` e opções de HTTPS/cookies. Validar o comando novamente com as variáveis reais da VPS antes de liberar o domínio.
- SQLite é usado no desenvolvimento; PostgreSQL e Docker estão previstos para produção.
- O repositório inclui configuração de proxy Caddy com HTTPS para VPS, mas isso não significa que uma VPS, domínio ou DNS já estejam contratados ou ativos.
- Nenhum endereço público deve ser prometido até que o responsável forneça domínio/IP e a implantação seja validada.
- Dados demonstrativos devem ser substituídos por informações oficiais revisadas pela APRAFAP antes da divulgação.
- O mapa de comunidades permanece como possibilidade futura; não há dados de localização aprovados para publicação.
