from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image
from qrcode.image.svg import SvgPathImage

from .forms import OportunidadeForm, ProjetoAcaoForm
from .models import (
    FotoGaleria,
    Noticia,
    Oportunidade,
    ProjetoAcao,
    PublicacaoTransparencia,
    SolicitacaoAcesso,
)


@override_settings(STORAGES={
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
})
class TransparenciaDashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        PublicacaoTransparencia.objects.create(
            titulo='Recurso para produção',
            categoria='financeiro',
            descricao='Recurso publicado para apoio à produção.',
            valor=Decimal('1200.00'),
            publicado=True,
        )
        PublicacaoTransparencia.objects.create(
            titulo='=1+1',
            categoria='maquinario',
            descricao='Máquina agrícola disponível.',
            valor=Decimal('800.00'),
            documento='transparencia/relatorio.pdf',
            publicado=True,
        )
        PublicacaoTransparencia.objects.create(
            titulo='Registro ainda não publicado',
            categoria='financeiro',
            descricao='Este registro não deve aparecer no portal público.',
            valor=Decimal('99999.00'),
            publicado=False,
        )
        ProjetoAcao.objects.create(
            titulo='Encontro de produtores',
            tipo='atividade',
            resumo='Encontro para troca de experiências entre produtores.',
            publicado=True,
        )
        ProjetoAcao.objects.create(
            titulo='Ação em preparação',
            tipo='projeto',
            resumo='Esta ação ainda não foi divulgada.',
            publicado=False,
        )

    def test_dashboard_only_summarizes_published_records(self):
        response = self.client.get('/transparencia/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dashboard']['total_publicacoes'], 2)
        self.assertEqual(response.context['dashboard']['valor_total'], Decimal('2000.00'))
        self.assertEqual(response.context['dashboard']['publicacoes_bens'], 1)
        self.assertEqual(response.context['dashboard']['documentos'], 1)
        self.assertContains(response, 'Recurso para produção')
        self.assertContains(response, '💰')
        self.assertContains(response, 'data-manager-summary=""')
        self.assertContains(response, 'data-manager-recommendation=""')
        self.assertNotContains(response, 'O painel reúne')

    def test_qr_code_returns_svg_for_the_site(self):
        response = self.client.get('/qrcode/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/svg+xml')
        self.assertIn(b'<svg', response.content)

    @override_settings(SITE_URL='https://aprafap.org.br')
    @patch('institucional.views.qrcode.make')
    def test_qr_code_uses_the_canonical_site_url_when_configured(self, make_qr):
        make_qr.return_value.save.side_effect = lambda output: output.write(b'<svg/>')

        response = self.client.get('/qrcode/')

        self.assertEqual(response.status_code, 200)
        make_qr.assert_called_once_with(
            'https://aprafap.org.br/',
            image_factory=SvgPathImage,
            box_size=6,
            border=4,
        )

    @override_settings(SITE_URL='https://aprafap.org.br')
    @patch('institucional.views.qrcode.make')
    def test_project_qr_code_targets_its_public_detail_page(self, make_qr):
        make_qr.return_value.save.side_effect = lambda output: output.write(b'<svg/>')
        project = ProjetoAcao.objects.get(titulo='Encontro de produtores')

        response = self.client.get(
            reverse('projeto_qrcode', args=[project.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/svg+xml')
        self.assertEqual(response.content, b'<svg/>')
        make_qr.assert_called_once_with(
            f'https://aprafap.org.br/projetos-acoes/{project.pk}/',
            image_factory=SvgPathImage,
            box_size=6,
            border=4,
        )

    def test_public_project_detail_only_shows_published_projects(self):
        published_project = ProjetoAcao.objects.get(
            titulo='Encontro de produtores'
        )
        draft_project = ProjetoAcao.objects.get(titulo='Ação em preparação')

        response = self.client.get(
            reverse('projeto_publico', args=[published_project.pk])
        )
        draft_response = self.client.get(
            reverse('projeto_publico', args=[draft_project.pk])
        )
        draft_qr_response = self.client.get(
            reverse('projeto_qrcode', args=[draft_project.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Encontro de produtores')
        self.assertEqual(draft_response.status_code, 404)
        self.assertEqual(draft_qr_response.status_code, 404)

    def test_csv_export_respects_filters_and_neutralizes_formulas(self):
        response = self.client.get(
            '/transparencia/exportar/',
            {'categoria': 'maquinario', 'busca': '=1+1'},
        )
        conteudo = response.content.decode('utf-8-sig')

        self.assertEqual(response.status_code, 200)
        self.assertIn('text/csv', response['Content-Type'])
        self.assertIn("'=1+1", conteudo)
        self.assertIn('🚜', conteudo)
        self.assertNotIn('Recurso para produção', conteudo)
        self.assertNotIn('Registro ainda não publicado', conteudo)

    def test_project_export_includes_icons_and_only_published_items(self):
        ProjetoAcao.objects.create(
            titulo='=1+1',
            tipo='projeto',
            resumo='Projeto publicado.',
            publicado=True,
        )

        response = self.client.get('/projetos-acoes/exportar/')
        conteudo = response.content.decode('utf-8-sig')

        self.assertEqual(response.status_code, 200)
        self.assertIn('text/csv', response['Content-Type'])
        self.assertIn('📌', conteudo)
        self.assertIn("'=1+1", conteudo)
        self.assertIn('Encontro de produtores', conteudo)
        self.assertNotIn('Ação em preparação', conteudo)

    def test_homepage_shows_image_recent_publications_and_staff_link(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'institucional/images/agricultura-familiar.jpeg')
        self.assertContains(response, 'id="galeria"')
        self.assertContains(response, 'Galeria de atividades')
        self.assertContains(response, 'Produção de hortaliças')
        self.assertContains(response, 'Criação de caprinos')
        self.assertContains(response, 'Feira da agricultura familiar')
        self.assertContains(response, 'Notícias e comunicados')
        self.assertContains(response, 'aspect-video')
        self.assertContains(response, 'Oportunidades')
        self.assertContains(response, 'Publicações recentes')
        self.assertContains(response, 'Recurso para produção')
        self.assertContains(response, 'Encontro de produtores')
        self.assertNotContains(response, 'Ação em preparação')
        self.assertContains(response, 'Assistente digital')
        self.assertContains(response, '/gestao/projetos/novo/')
        self.assertContains(response, reverse('gestao_login'))
        self.assertContains(response, 'Área da equipe')
        self.assertContains(response, 'qrcode/')
        self.assertContains(response, 'Exportar publicações')
        self.assertContains(response, 'Exportar projetos e ações')
        self.assertContains(response, reverse('apresentacao_cliente'))
        self.assertContains(response, 'Ver slides de apresentação')
        self.assertContains(response, '/documentacao/')
        self.assertContains(
            response,
            'data-transparency-url="/transparencia/#publicacoes"',
        )

    def test_client_presentation_is_available_from_its_public_route(self):
        response = self.client.get(reverse('apresentacao_cliente'))
        content = b''.join(response.streaming_content)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/html; charset=utf-8')
        self.assertIn(b'Apresenta\xc3\xa7\xc3\xa3o do Portal APRAFAP', content)
        self.assertIn(b'aria-label="1 de 8"', content)

    @patch(
        'institucional.views.timezone.localdate',
        return_value=date(2026, 12, 13),
    )
    def test_homepage_uses_live_public_counts_and_only_active_opportunities(
        self,
        _localdate,
    ):
        Noticia.objects.create(
            titulo='Comunicado publicado',
            categoria='comunicado',
            resumo='Informação confirmada.',
            conteudo='Texto oficial.',
            publicado=True,
        )
        Noticia.objects.create(
            titulo='Comunicado em rascunho',
            categoria='comunicado',
            resumo='Não divulgar.',
            conteudo='Rascunho.',
            publicado=False,
        )
        Oportunidade.objects.create(
            titulo='Edital com prazo vigente',
            categoria='edital',
            resumo='Inscrições abertas.',
            descricao='Consulte as condições.',
            prazo=date(2026, 12, 23),
            link_inscricao='https://example.org/inscricao',
            publicado=True,
        )
        Oportunidade.objects.create(
            titulo='Edital encerrado',
            categoria='edital',
            resumo='Prazo encerrado.',
            descricao='Inscrições encerradas.',
            prazo=date(2026, 12, 12),
            publicado=True,
        )

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        indicators = response.context['indicadores_publicos']
        self.assertEqual(indicators['projetos'], 0)
        self.assertEqual(indicators['atividades'], 1)
        self.assertEqual(indicators['noticias'], 1)
        self.assertEqual(indicators['publicacoes'], 2)
        self.assertContains(response, 'Comunicado publicado')
        self.assertNotContains(response, 'Comunicado em rascunho')
        self.assertNotContains(response, 'Exemplo demonstrativo · Comunicado')
        self.assertContains(response, 'Edital com prazo vigente')
        self.assertNotContains(response, 'Edital encerrado')
        self.assertNotContains(
            response,
            'Exemplo demonstrativo · Programa de incentivo',
        )

    def test_demo_content_command_seeds_labeled_records_without_counting_them(self):
        ProjetoAcao.objects.all().delete()
        Noticia.objects.all().delete()
        Oportunidade.objects.all().delete()
        PublicacaoTransparencia.objects.all().delete()
        FotoGaleria.objects.all().delete()

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                call_command('load_demo_content')
                call_command('load_demo_content')

                self.assertEqual(
                    ProjetoAcao.objects.filter(is_demo=True).count(),
                    1,
                )
                self.assertEqual(Noticia.objects.filter(is_demo=True).count(), 3)
                self.assertEqual(
                    Oportunidade.objects.filter(is_demo=True).count(),
                    1,
                )
                self.assertEqual(
                    PublicacaoTransparencia.objects.filter(
                        is_demo=True,
                    ).count(),
                    3,
                )
                self.assertEqual(
                    FotoGaleria.objects.filter(is_demo=True).count(),
                    8,
                )

                homepage = self.client.get('/')
                self.assertEqual(
                    homepage.context['fotos_galeria'].count(),
                    8,
                )
                transparency = self.client.get(reverse('transparencia'))
                spreadsheet = self.client.get(
                    reverse('transparencia_exportar')
                )

                self.assertContains(homepage, 'Fortalecimento da produção rural')
                self.assertContains(
                    homepage,
                    'Exemplo demonstrativo',
                )
                self.assertContains(homepage, 'Capacitação e troca de conhecimentos')
                self.assertContains(
                    homepage,
                    'Agricultura familiar fortalece a produção de alimentos',
                )
                self.assertContains(homepage, 'aspect-video')
                self.assertContains(homepage, 'Prazo: consulte publicação oficial')
                self.assertContains(
                    homepage,
                    'Documento demonstrativo',
                )
                self.assertEqual(
                    homepage.context['indicadores_publicos']['projetos'],
                    0,
                )
                self.assertEqual(
                    homepage.context['indicadores_publicos']['noticias'],
                    0,
                )
                self.assertEqual(
                    transparency.context['dashboard']['total_publicacoes'],
                    0,
                )
                self.assertContains(
                    transparency,
                    'não entram nos indicadores nem na planilha exportada',
                )
                self.assertNotContains(
                    spreadsheet,
                    'Relatório demonstrativo',
                )

                noticia = Noticia.objects.get(
                    titulo=(
                        'Agricultura familiar fortalece a produção de alimentos'
                    ),
                    is_demo=True,
                )
                self.assertTrue(noticia.imagem)
                noticia_detail = self.client.get(
                    reverse('noticia_publica', args=[noticia.pk])
                )
                noticia_image = self.client.get(
                    reverse('imagem_noticia', args=[noticia.pk])
                )
                self.assertContains(noticia_detail, 'aspect-video')
                self.assertEqual(noticia_image.status_code, 200)
                noticia_image.close()

                for foto in FotoGaleria.objects.filter(is_demo=True):
                    image_response = self.client.get(
                        reverse('imagem_galeria', args=[foto.pk])
                    )
                    self.assertEqual(image_response.status_code, 200)
                    image_response.close()

    def test_real_publication_replaces_demo_examples_and_stays_exportable(self):
        ProjetoAcao.objects.all().delete()
        Noticia.objects.all().delete()
        Oportunidade.objects.all().delete()
        PublicacaoTransparencia.objects.all().delete()
        FotoGaleria.objects.all().delete()

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                call_command('load_demo_content')
                Noticia.objects.create(
                    titulo='Notícia oficial cadastrada',
                    categoria='institucional',
                    resumo='Informação confirmada pela associação.',
                    conteudo='Conteúdo institucional oficial.',
                    publicado=True,
                )
                PublicacaoTransparencia.objects.create(
                    titulo='Relatório oficial',
                    categoria='institucional',
                    descricao='Documento oficial conferido.',
                    publicado=True,
                )

                homepage = self.client.get('/')
                transparency = self.client.get(reverse('transparencia'))
                spreadsheet = self.client.get(
                    reverse('transparencia_exportar')
                )
                demo_project = ProjetoAcao.objects.get(is_demo=True)

                self.assertContains(homepage, 'Notícia oficial cadastrada')
                self.assertNotContains(
                    homepage,
                    'APRAFAP reforça a importância da participação',
                )
                self.assertContains(transparency, 'Relatório oficial')
                self.assertNotContains(
                    transparency,
                    'Prestação de contas demonstrativa',
                )
                self.assertContains(spreadsheet, 'Relatório oficial')
                self.assertNotContains(
                    spreadsheet,
                    'Prestação de contas demonstrativa',
                )
                self.assertEqual(
                    transparency.context['dashboard']['total_publicacoes'],
                    1,
                )
                self.assertEqual(
                    self.client.get(
                        reverse('projeto_qrcode', args=[demo_project.pk])
                    ).status_code,
                    404,
                )
                staff_user = get_user_model().objects.create_user(
                    username='equipe-sem-demo',
                    password='senha-de-teste',
                    is_staff=True,
                )
                self.client.force_login(staff_user)
                management = self.client.get(reverse('gestao_inicio'))
                self.assertEqual(management.status_code, 200)
                self.assertEqual(
                    management.context['dashboard']['publicacoes'],
                    1,
                )
                self.assertEqual(
                    management.context['dashboard']['projetos_acoes'],
                    0,
                )
                self.assertNotContains(
                    management,
                    'Relatório demonstrativo de atividades da associação',
                )

    def test_published_news_and_opportunities_have_public_details(self):
        news = Noticia.objects.create(
            titulo='Reunião da associação',
            categoria='reuniao',
            resumo='Convite para reunião.',
            conteudo='Informações da reunião.',
            publicado=True,
        )
        draft_news = Noticia.objects.create(
            titulo='Comunicado privado',
            categoria='comunicado',
            resumo='Rascunho.',
            conteudo='Não publicado.',
            publicado=False,
        )
        opportunity = Oportunidade.objects.create(
            titulo='Curso publicado',
            categoria='curso',
            resumo='Curso para produtores.',
            descricao='Consulte os detalhes.',
            link_inscricao='https://example.org/curso',
            publicado=True,
        )
        draft_opportunity = Oportunidade.objects.create(
            titulo='Curso em rascunho',
            categoria='curso',
            resumo='Ainda não publicar.',
            descricao='Rascunho.',
            publicado=False,
        )

        news_response = self.client.get(
            reverse('noticia_publica', args=[news.pk])
        )
        draft_news_response = self.client.get(
            reverse('noticia_publica', args=[draft_news.pk])
        )
        opportunity_response = self.client.get(
            reverse('oportunidade_publica', args=[opportunity.pk])
        )
        draft_opportunity_response = self.client.get(
            reverse('oportunidade_publica', args=[draft_opportunity.pk])
        )

        self.assertEqual(news_response.status_code, 200)
        self.assertContains(news_response, 'Compartilhar no WhatsApp')
        self.assertEqual(draft_news_response.status_code, 404)
        self.assertEqual(opportunity_response.status_code, 200)
        self.assertContains(opportunity_response, 'https://example.org/curso')
        self.assertEqual(draft_opportunity_response.status_code, 404)

    def test_news_and_opportunity_forms_require_https_external_links(self):
        form_data = {
            'titulo': 'Oportunidade',
            'categoria': 'curso',
            'resumo': 'Curso para agricultores.',
            'descricao': 'Detalhes confirmados.',
            'link_inscricao': 'http://example.org/curso',
        }

        form = OportunidadeForm(data=form_data)

        self.assertFalse(form.is_valid())
        self.assertIn('link_inscricao', form.errors)

    def test_gallery_image_is_only_served_for_published_entries(self):
        image_buffer = BytesIO()
        Image.new('RGB', (1, 1), color='green').save(image_buffer, format='PNG')
        image_content = image_buffer.getvalue()
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                published_photo = FotoGaleria.objects.create(
                    titulo='Foto de atividade autorizada',
                    categoria='atividade',
                    imagem=SimpleUploadedFile(
                        'atividade.png',
                        image_content,
                        content_type='image/png',
                    ),
                    publicado=True,
                )
                draft_photo = FotoGaleria.objects.create(
                    titulo='Foto ainda em revisão',
                    categoria='reuniao',
                    imagem=SimpleUploadedFile(
                        'rascunho.png',
                        image_content,
                        content_type='image/png',
                    ),
                    publicado=False,
                )

                published_response = self.client.get(
                    reverse('imagem_galeria', args=[published_photo.pk])
                )
                draft_response = self.client.get(
                    reverse('imagem_galeria', args=[draft_photo.pk])
                )

                self.assertEqual(published_response.status_code, 200)
                self.assertEqual(published_response['Content-Type'], 'image/png')
                self.assertEqual(
                    b''.join(published_response.streaming_content),
                    image_content,
                )
                self.assertEqual(draft_response.status_code, 404)

    def test_public_documentation_explains_site_and_access_flow(self):
        response = self.client.get('/documentacao/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Documentação do projeto')
        self.assertContains(response, 'Áreas e funcionalidades')
        self.assertContains(response, 'Fluxo de publicação')
        self.assertContains(response, 'Contas e permissões')
        self.assertContains(
            response,
            'não confirma automaticamente a veracidade dos dados',
        )
        self.assertContains(response, '/gestao/entrar/')

    def test_homepage_uses_clearly_labeled_examples_when_sections_are_empty(self):
        PublicacaoTransparencia.objects.all().delete()
        ProjetoAcao.objects.all().delete()

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Como funciona o portal')
        self.assertContains(response, 'Exemplo demonstrativo')
        self.assertContains(response, 'não representa projeto oficial cadastrado pela APRAFAP')
        self.assertContains(response, 'Fortalecimento da produção rural')
        self.assertContains(response, 'APRAFAP reforça a importância da participação')
        self.assertContains(response, 'Programa de incentivo à agricultura familiar')
        self.assertContains(response, 'galeria-agricultura-familiar.jpeg')
        self.assertContains(response, 'galeria-capacitacao-rural.jpeg')
        self.assertContains(response, 'galeria-reuniao-produtores.jpeg')
        self.assertContains(response, 'galeria-desenvolvimento-rural.jpeg')
        self.assertContains(response, 'galeria-producao-hortalicas.jpeg')
        self.assertContains(response, 'galeria-criacao-caprinos.jpeg')
        self.assertContains(response, 'galeria-capacitacao-produtores.jpeg')
        self.assertContains(response, 'galeria-feira-agricultura-familiar.jpeg')
        self.assertContains(response, 'não é um documento ou registro oficial')

    def test_transparency_page_links_to_restricted_publication_form(self):
        response = self.client.get('/transparencia/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Cadastrar publicação')
        self.assertContains(
            response,
            '/gestao/publicacoes/nova/',
        )
        self.assertContains(response, 'id="assistente-digital"')

    def test_login_page_offers_public_access_request(self):
        response = self.client.get('/gestao/entrar/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Solicitar login e senha da equipe')
        self.assertContains(response, '/gestao/cadastrar-acesso/')

    def test_public_access_request_creates_inactive_non_staff_account(self):
        response = self.client.post(
            '/gestao/cadastrar-acesso/',
            {
                'first_name': 'Pessoa',
                'last_name': 'Solicitante',
                'email': 'solicitante@example.com',
                'username': 'solicitante',
                'password1': 'T$9mK2!qP8nR',
                'password2': 'T$9mK2!qP8nR',
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/gestao/entrar/')
        user = get_user_model().objects.get(username='solicitante')
        self.assertFalse(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password('T$9mK2!qP8nR'))
        self.assertTrue(
            SolicitacaoAcesso.objects.filter(usuario=user).exists()
        )
        login_response = self.client.post(
            '/gestao/entrar/',
            {
                'username': 'solicitante',
                'password': 'T$9mK2!qP8nR',
            },
        )
        self.assertEqual(login_response.status_code, 200)
        self.assertContains(
            login_response,
            'só será liberado depois da aprovação',
        )

    def test_only_superuser_can_approve_access_requests(self):
        user = get_user_model().objects.create_user(
            username='aguardando-aprovacao',
            password='T$9mK2!qP8nR',
            is_active=False,
        )
        solicitacao = SolicitacaoAcesso.objects.create(usuario=user)

        staff_user = get_user_model().objects.create_user(
            username='equipe-sem-superuser',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)
        self.assertEqual(
            self.client.get('/gestao/solicitacoes-acesso/').status_code,
            403,
        )

        superuser = get_user_model().objects.create_superuser(
            username='administrador',
            email='administrador@example.com',
            password='senha-de-teste',
        )
        self.client.force_login(superuser)
        response = self.client.post(
            '/gestao/solicitacoes-acesso/',
            {
                'solicitacao_id': solicitacao.pk,
                'acao': 'aprovar',
            },
        )

        self.assertRedirects(response, '/gestao/solicitacoes-acesso/')
        user.refresh_from_db()
        self.assertTrue(user.is_active)
        self.assertTrue(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertFalse(
            SolicitacaoAcesso.objects.filter(pk=solicitacao.pk).exists()
        )
        self.client.logout()
        login_response = self.client.post(
            '/gestao/entrar/',
            {
                'username': user.username,
                'password': 'T$9mK2!qP8nR',
            },
        )
        self.assertEqual(login_response.status_code, 302)
        self.assertEqual(login_response['Location'], '/gestao/')

    def test_superuser_can_reject_and_remove_pending_access_request(self):
        user = get_user_model().objects.create_user(
            username='conta-recusada',
            password='T$9mK2!qP8nR',
            is_active=False,
        )
        solicitacao = SolicitacaoAcesso.objects.create(usuario=user)
        superuser = get_user_model().objects.create_superuser(
            username='admin-recusa',
            email='admin-recusa@example.com',
            password='senha-de-teste',
        )
        self.client.force_login(superuser)

        response = self.client.post(
            '/gestao/solicitacoes-acesso/',
            {
                'solicitacao_id': solicitacao.pk,
                'acao': 'recusar',
            },
        )

        self.assertRedirects(response, '/gestao/solicitacoes-acesso/')
        self.assertFalse(
            get_user_model().objects.filter(pk=user.pk).exists()
        )

    def test_staff_area_redirects_anonymous_visitors_to_custom_login(self):
        response = self.client.get('/gestao/')

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response['Location'].startswith('/gestao/entrar/'))

    def test_staff_dashboard_summarizes_records_and_builds_chart_data(self):
        staff_user = get_user_model().objects.create_user(
            username='gerente-dashboard',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get('/gestao/')

        self.assertEqual(response.status_code, 200)
        dashboard = response.context['dashboard']
        self.assertEqual(dashboard['total_registros'], 5)
        self.assertEqual(dashboard['publicacoes'], 3)
        self.assertEqual(dashboard['projetos_acoes'], 2)
        self.assertEqual(dashboard['publicados'], 3)
        self.assertEqual(dashboard['rascunhos'], 2)
        self.assertEqual(dashboard['documentos'], 1)
        self.assertEqual(dashboard['valor_publicado'], Decimal('2000.00'))
        self.assertEqual(dashboard['status_registros'][0]['percentual'], 60)
        self.assertEqual(dashboard['status_registros'][1]['percentual'], 40)
        self.assertIn('conic-gradient(', dashboard['status_gradiente'])
        self.assertIn('conic-gradient(', dashboard['categorias_gradiente'])
        self.assertIn(
            '3 publicações e 2 projetos ou ações',
            dashboard['resumo_automatico'],
        )
        self.assertIn(
            '3 registros publicados; 2 registros em rascunho',
            dashboard['resumo_automatico'],
        )
        self.assertIn('R$ 2.000,00', dashboard['resumo_automatico'])
        self.assertContains(response, 'Resumo e orientação dos cadastros')
        self.assertContains(response, 'Resumo dos cadastros')
        self.assertContains(response, 'data-manager-summary="O painel reúne')
        self.assertContains(response, 'data-manager-recommendation="Revise 2 rascunhos')
        self.assertContains(response, 'role="img"')
        self.assertContains(
            response,
            'Categoria de publicação mais frequente: Recursos financeiros',
        )
        self.assertContains(response, 'não enviam informações a serviços externos')
        self.assertContains(response, 'O que devo fazer agora?')
        self.assertContains(response, reverse('gestao_projetos'))
        self.assertContains(response, reverse('gestao_projetos_etiquetas'))
        self.assertContains(response, 'Atalhos rápidos da gestão')
        self.assertContains(
            response,
            'aria-label="Excluir publicação: Recurso para produção"',
        )
        self.assertContains(
            response,
            'aria-label="Excluir projeto ou ação: Encontro de produtores"',
        )

    def test_staff_dashboard_handles_empty_data_without_invalid_chart_values(self):
        PublicacaoTransparencia.objects.all().delete()
        ProjetoAcao.objects.all().delete()
        staff_user = get_user_model().objects.create_user(
            username='gerente-dashboard-vazio',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get('/gestao/')

        self.assertEqual(response.status_code, 200)
        dashboard = response.context['dashboard']
        self.assertEqual(dashboard['total_registros'], 0)
        self.assertEqual(dashboard['valor_publicado'], Decimal('0.00'))
        self.assertEqual(
            [item['percentual'] for item in dashboard['status_registros']],
            [0, 0],
        )
        self.assertEqual(
            dashboard['status_gradiente'],
            'conic-gradient(#e5e7eb 0% 100%)',
        )
        self.assertEqual(
            dashboard['categorias_gradiente'],
            'conic-gradient(#e5e7eb 0% 100%)',
        )
        self.assertIn(
            'Ainda não há publicações, projetos ou ações cadastrados',
            dashboard['resumo_automatico'],
        )
        self.assertIn('Comece cadastrando uma iniciativa', dashboard['recomendacao'])
        self.assertContains(response, 'id="assistente-digital"')

    @patch('institucional.views.timezone.localdate', return_value=date(2026, 1, 1))
    def test_staff_dashboard_agenda_shows_upcoming_and_active_initiatives(self, _localdate):
        ProjetoAcao.objects.create(
            titulo='Atividade em andamento',
            tipo='atividade',
            resumo='Ação em andamento.',
            data_inicio=date(2025, 12, 20),
            data_fim=date(2026, 1, 5),
            publicado=True,
        )
        ProjetoAcao.objects.create(
            titulo='Próxima capacitação',
            tipo='evento',
            resumo='Capacitação agendada.',
            data_inicio=date(2026, 2, 1),
            publicado=False,
        )
        ProjetoAcao.objects.create(
            titulo='Evento encerrado',
            tipo='evento',
            resumo='Evento passado.',
            data_inicio=date(2025, 11, 1),
            data_fim=date(2025, 11, 2),
            publicado=True,
        )
        staff_user = get_user_model().objects.create_user(
            username='gerente-agenda',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get('/gestao/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Atividade em andamento')
        self.assertContains(response, 'Próxima capacitação')
        self.assertContains(response, 'Período ativo')
        self.assertContains(response, 'Próxima')
        self.assertContains(response, 'Rascunho')
        self.assertEqual(
            [
                projeto.titulo
                for projeto in response.context['proximas_iniciativas']
            ],
            ['Atividade em andamento', 'Próxima capacitação'],
        )

    def test_staff_dashboard_summary_uses_singular_counts_and_specific_guidance(self):
        PublicacaoTransparencia.objects.all().delete()
        ProjetoAcao.objects.all().delete()
        ProjetoAcao.objects.create(
            titulo='Ação publicada',
            tipo='projeto',
            resumo='Resumo de teste.',
            publicado=True,
        )
        staff_user = get_user_model().objects.create_user(
            username='gerente-resumo-singular',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get('/gestao/')

        self.assertEqual(response.status_code, 200)
        dashboard = response.context['dashboard']
        self.assertIn(
            '0 publicações e 1 projeto ou ação',
            dashboard['resumo_automatico'],
        )
        self.assertIn(
            '1 registro publicado; 0 registros em rascunho',
            dashboard['resumo_automatico'],
        )
        self.assertIn(
            'Não há publicações de transparência',
            dashboard['recomendacao'],
        )

    def test_unpublished_documents_are_not_served(self):
        publication = PublicacaoTransparencia.objects.create(
            titulo='Documento em rascunho',
            categoria='prestacao',
            descricao='Documento ainda não publicado.',
            documento='transparencia/rascunho.pdf',
            publicado=False,
        )

        document_response = self.client.get(
            reverse('documento_publicacao', args=[publication.pk])
        )

        self.assertEqual(document_response.status_code, 404)

    def test_published_record_without_document_returns_not_found(self):
        publication = PublicacaoTransparencia.objects.create(
            titulo='Publicação sem arquivo',
            categoria='prestacao',
            descricao='Ainda sem documento anexado.',
            publicado=True,
        )

        response = self.client.get(
            reverse('documento_publicacao', args=[publication.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_published_document_is_served_as_download(self):
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                publication = PublicacaoTransparencia.objects.create(
                    titulo='Prestação publicada',
                    categoria='prestacao',
                    descricao='Documento público.',
                    documento=SimpleUploadedFile(
                        'prestacao.pdf',
                        b'%PDF-1.4 conteudo de teste',
                        content_type='application/pdf',
                    ),
                    publicado=True,
                )

                response = self.client.get(
                    reverse(
                        'documento_publicacao',
                        args=[publication.pk],
                    )
                )

                self.assertEqual(response.status_code, 200)
                self.assertIn('attachment', response['Content-Disposition'])
                self.assertEqual(
                    b''.join(response.streaming_content),
                    b'%PDF-1.4 conteudo de teste',
                )

    def test_project_form_does_not_expose_photo_or_video_fields(self):
        form = ProjetoAcaoForm()

        self.assertNotIn('imagem', form.fields)
        self.assertNotIn('video_url', form.fields)

    def test_non_staff_user_cannot_access_custom_management_area(self):
        user = get_user_model().objects.create_user(
            username='visitante',
            password='senha-de-teste',
        )
        self.client.force_login(user)

        response = self.client.get('/gestao/')
        projects_response = self.client.get(reverse('gestao_projetos'))
        publications_response = self.client.get(reverse('gestao_publicacoes'))

        self.assertEqual(response.status_code, 403)
        self.assertEqual(projects_response.status_code, 403)
        self.assertEqual(publications_response.status_code, 403)

    def test_staff_dashboard_links_to_publication_management(self):
        staff_user = get_user_model().objects.create_user(
            username='equipe-link-publicacoes',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get(reverse('gestao_inicio'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('gestao_publicacoes'))

    def test_staff_can_search_and_filter_project_management_list(self):
        staff_user = get_user_model().objects.create_user(
            username='equipe-projetos-filtro',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get(
            reverse('gestao_projetos'),
            {
                'q': 'Encontro',
                'status': 'publicados',
                'tipo': 'atividade',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['projetos'].paginator.count, 1)
        self.assertContains(response, 'Encontro de produtores')
        self.assertNotContains(response, 'Ação em preparação')

    def test_staff_can_search_and_filter_publication_management_list(self):
        staff_user = get_user_model().objects.create_user(
            username='equipe-publicacoes-filtro',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get(
            reverse('gestao_publicacoes'),
            {
                'q': 'Recurso para produção',
                'status': 'publicadas',
                'categoria': 'financeiro',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['publicacoes'].paginator.count, 1)
        self.assertContains(response, 'Recurso para produção')
        self.assertNotContains(response, 'Registro ainda não publicado')
        self.assertContains(response, 'Buscar e filtrar')

    def test_staff_can_manage_news_opportunities_and_gallery(self):
        staff_user = get_user_model().objects.create_user(
            username='equipe-conteudos',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get(reverse('gestao_conteudos'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Notícias e comunicados')
        self.assertContains(response, 'Oportunidades')
        self.assertContains(response, 'Galeria de atividades')

        news_response = self.client.post(
            reverse('gestao_conteudo_novo', args=['noticias']),
            {
                'titulo': 'Notícia cadastrada pela equipe',
                'categoria': 'comunicado',
                'resumo': 'Aviso oficial.',
                'conteudo': 'Conteúdo revisado pela associação.',
                'publicado': 'on',
            },
        )
        opportunity_response = self.client.post(
            reverse('gestao_conteudo_novo', args=['oportunidades']),
            {
                'titulo': 'Capacitação cadastrada',
                'categoria': 'curso',
                'resumo': 'Formação confirmada.',
                'descricao': 'Detalhes e instruções.',
                'link_inscricao': 'https://example.org/capacitacao',
                'publicado': 'on',
            },
        )

        self.assertRedirects(news_response, reverse('gestao_conteudos'))
        self.assertRedirects(opportunity_response, reverse('gestao_conteudos'))
        news = Noticia.objects.get(titulo='Notícia cadastrada pela equipe')
        opportunity = Oportunidade.objects.get(
            titulo='Capacitação cadastrada'
        )
        self.assertIsNotNone(news.publicado_em)
        self.assertIsNotNone(opportunity.publicado_em)

        image_buffer = BytesIO()
        Image.new('RGB', (1, 1), color='green').save(image_buffer, format='PNG')
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                gallery_response = self.client.post(
                    reverse('gestao_conteudo_novo', args=['galeria']),
                    {
                        'titulo': 'Registro da atividade',
                        'categoria': 'atividade',
                        'legenda': 'Imagem autorizada.',
                        'data_registro': '2026-12-13',
                        'publicado': 'on',
                        'imagem': SimpleUploadedFile(
                            'atividade.png',
                            image_buffer.getvalue(),
                            content_type='image/png',
                        ),
                    },
                )

                self.assertRedirects(
                    gallery_response,
                    reverse('gestao_conteudos'),
                )
                self.assertTrue(
                    FotoGaleria.objects.filter(
                        titulo='Registro da atividade',
                        publicado=True,
                    ).exists()
                )

        delete_response = self.client.post(
            reverse(
                'gestao_conteudo_excluir',
                args=['noticias', news.pk],
            )
        )
        self.assertRedirects(delete_response, reverse('gestao_conteudos'))
        self.assertFalse(Noticia.objects.filter(pk=news.pk).exists())

    def test_non_staff_cannot_access_editorial_content_management(self):
        user = get_user_model().objects.create_user(
            username='visitante-conteudo',
            password='senha-de-teste',
        )
        self.client.force_login(user)

        manager_response = self.client.get(reverse('gestao_conteudos'))
        create_response = self.client.get(
            reverse('gestao_conteudo_novo', args=['noticias'])
        )

        self.assertEqual(manager_response.status_code, 403)
        self.assertEqual(create_response.status_code, 403)

    def test_staff_can_open_printable_qr_labels_for_published_projects(self):
        staff_user = get_user_model().objects.create_user(
            username='equipe-etiquetas',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get(reverse('gestao_projetos_etiquetas'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Encontro de produtores')
        self.assertContains(response, reverse(
            'projeto_qrcode',
            args=[ProjetoAcao.objects.get(titulo='Encontro de produtores').pk],
        ))
        self.assertNotContains(response, 'Ação em preparação')

    def test_non_staff_user_cannot_delete_records(self):
        user = get_user_model().objects.create_user(
            username='visitante-exclusao',
            password='senha-de-teste',
        )
        publication = PublicacaoTransparencia.objects.get(
            titulo='Recurso para produção'
        )
        project = ProjetoAcao.objects.get(titulo='Encontro de produtores')
        self.client.force_login(user)

        publication_response = self.client.post(
            reverse('gestao_publicacao_excluir', args=[publication.pk])
        )
        project_response = self.client.post(
            reverse('gestao_projeto_excluir', args=[project.pk])
        )

        self.assertEqual(publication_response.status_code, 403)
        self.assertEqual(project_response.status_code, 403)
        self.assertTrue(
            PublicacaoTransparencia.objects.filter(pk=publication.pk).exists()
        )
        self.assertTrue(ProjetoAcao.objects.filter(pk=project.pk).exists())

    def test_staff_can_delete_records_only_with_post(self):
        staff_user = get_user_model().objects.create_user(
            username='equipe-exclusao',
            password='senha-de-teste',
            is_staff=True,
        )
        publication = PublicacaoTransparencia.objects.get(
            titulo='Recurso para produção'
        )
        project = ProjetoAcao.objects.get(titulo='Encontro de produtores')
        self.client.force_login(staff_user)

        publication_url = reverse(
            'gestao_publicacao_excluir',
            args=[publication.pk],
        )
        project_url = reverse('gestao_projeto_excluir', args=[project.pk])

        self.assertEqual(self.client.get(publication_url).status_code, 405)
        self.assertEqual(self.client.get(project_url).status_code, 405)
        self.assertTrue(
            PublicacaoTransparencia.objects.filter(pk=publication.pk).exists()
        )
        self.assertTrue(ProjetoAcao.objects.filter(pk=project.pk).exists())

        publication_response = self.client.post(publication_url)
        project_response = self.client.post(project_url)

        self.assertRedirects(publication_response, '/gestao/')
        self.assertRedirects(project_response, '/gestao/')
        self.assertFalse(
            PublicacaoTransparencia.objects.filter(pk=publication.pk).exists()
        )
        self.assertFalse(ProjetoAcao.objects.filter(pk=project.pk).exists())

    def test_staff_can_create_publication_and_project_in_custom_area(self):
        staff_user = get_user_model().objects.create_user(
            username='equipe',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        self.assertEqual(self.client.get('/gestao/').status_code, 200)
        self.assertEqual(
            self.client.get('/gestao/publicacoes/nova/').status_code,
            200,
        )
        self.assertEqual(
            self.client.get('/gestao/projetos/novo/').status_code,
            200,
        )

        response = self.client.post(
            '/gestao/publicacoes/nova/',
            {
                'titulo': 'Publicação cadastrada pela equipe',
                'categoria': 'financeiro',
                'descricao': 'Detalhes da publicação.',
                'publicado': 'on',
            },
        )
        self.assertRedirects(response, '/gestao/')
        publicacao = PublicacaoTransparencia.objects.get(
            titulo='Publicação cadastrada pela equipe'
        )
        self.assertTrue(publicacao.publicado)

        response = self.client.post(
            '/gestao/projetos/novo/',
            {
                'titulo': 'Projeto cadastrado pela equipe',
                'tipo': 'projeto',
                'resumo': 'Resumo do projeto.',
                'descricao': 'Detalhes do projeto.',
                'publicado': 'on',
            },
        )
        self.assertRedirects(response, '/gestao/')
        projeto = ProjetoAcao.objects.get(titulo='Projeto cadastrado pela equipe')
        self.assertTrue(projeto.publicado)

    def test_staff_gets_validation_errors_for_an_empty_submission(self):
        staff_user = get_user_model().objects.create_user(
            username='equipe-form',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.post('/gestao/publicacoes/nova/', {})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Este campo é obrigatório.')
        self.assertEqual(PublicacaoTransparencia.objects.count(), 3)

    def test_custom_login_authenticates_staff(self):
        staff_user = get_user_model().objects.create_user(
            username='equipe-login',
            password='senha-de-teste',
            is_staff=True,
        )

        response = self.client.post(
            '/gestao/entrar/',
            {
                'username': staff_user.username,
                'password': 'senha-de-teste',
                'next': '/gestao/',
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/gestao/')
        self.assertEqual(
            self.client.session['_auth_user_id'],
            str(staff_user.pk),
        )
