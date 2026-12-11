from decimal import Decimal

from django.test import TestCase, override_settings

from .models import PublicacaoTransparencia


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

    def test_dashboard_only_summarizes_published_records(self):
        response = self.client.get('/transparencia/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dashboard']['total_publicacoes'], 2)
        self.assertEqual(response.context['dashboard']['valor_total'], Decimal('2000.00'))
        self.assertEqual(response.context['dashboard']['publicacoes_bens'], 1)
        self.assertEqual(response.context['dashboard']['documentos'], 1)
        self.assertContains(response, 'Recurso para produção')
        self.assertNotContains(response, 'Registro ainda não publicado')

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
