from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.contrib.auth import get_user_model
from qrcode.image.svg import SvgPathImage

from .models import ProjetoAcao, PublicacaoTransparencia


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

    def test_csv_export_respects_filters_and_neutralizes_formulas(self):
        response = self.client.get(
            '/transparencia/exportar/',
            {'categoria': 'maquinario', 'busca': '=1+1'},
        )
        conteudo = response.content.decode('utf-8-sig')

        self.assertEqual(response.status_code, 200)
        self.assertIn('text/csv', response['Content-Type'])
        self.assertIn("'=1+1", conteudo)
        self.assertNotIn('Recurso para produção', conteudo)
        self.assertNotIn('Registro ainda não publicado', conteudo)

    def test_homepage_shows_image_recent_publications_and_staff_link(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'institucional/images/agricultura-familiar.jpeg')
        self.assertContains(response, 'Publicações recentes')
        self.assertContains(response, 'Recurso para produção')
        self.assertContains(response, 'Encontro de produtores')
        self.assertNotContains(response, 'Ação em preparação')
        self.assertContains(response, 'Assistente digital')
        self.assertContains(response, '/gestao/projetos/novo/')
        self.assertContains(response, 'qrcode/')
        self.assertContains(
            response,
            'data-transparency-url="/transparencia/#publicacoes"',
        )

    def test_transparency_page_links_to_restricted_publication_form(self):
        response = self.client.get('/transparencia/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Cadastrar publicação')
        self.assertContains(
            response,
            '/gestao/publicacoes/nova/',
        )
        self.assertContains(response, 'id="assistente-digital"')

    def test_staff_area_redirects_anonymous_visitors_to_custom_login(self):
        response = self.client.get('/gestao/')

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response['Location'].startswith('/gestao/entrar/'))

    def test_non_staff_user_cannot_access_custom_management_area(self):
        user = get_user_model().objects.create_user(
            username='visitante',
            password='senha-de-teste',
        )
        self.client.force_login(user)

        response = self.client.get('/gestao/')

        self.assertEqual(response.status_code, 403)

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
