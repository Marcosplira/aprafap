from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from institucional.models import (
    FotoGaleria,
    Noticia,
    Oportunidade,
    ProjetoAcao,
    PublicacaoTransparencia,
)


DEMO_IMAGE_DIRECTORY = (
    settings.BASE_DIR
    / 'institucional'
    / 'static'
    / 'institucional'
    / 'images'
    / 'demonstracao'
)

GALLERY_DEMOS = (
    {
        'titulo': 'Agricultura familiar',
        'categoria': 'atividade',
        'legenda': 'Imagem demonstrativa de trabalho em uma horta familiar.',
        'arquivo': 'galeria-agricultura-familiar.jpeg',
    },
    {
        'titulo': 'Capacitação rural',
        'categoria': 'capacitacao',
        'legenda': 'Imagem demonstrativa de encontro formativo.',
        'arquivo': 'galeria-capacitacao-rural.jpeg',
    },
    {
        'titulo': 'Reunião de produtores',
        'categoria': 'reuniao',
        'legenda': 'Imagem demonstrativa de reunião associativa.',
        'arquivo': 'galeria-reuniao-produtores.jpeg',
    },
    {
        'titulo': 'Desenvolvimento rural',
        'categoria': 'atividade',
        'legenda': 'Imagem demonstrativa de atividade agrícola.',
        'arquivo': 'galeria-desenvolvimento-rural.jpeg',
    },
    {
        'titulo': 'Produção de hortaliças',
        'categoria': 'atividade',
        'legenda': (
            'Exemplo demonstrativo de plantio e colheita na agricultura '
            'familiar.'
        ),
        'arquivo': 'galeria-producao-hortalicas.jpeg',
    },
    {
        'titulo': 'Criação de caprinos',
        'categoria': 'atividade',
        'legenda': 'Exemplo demonstrativo de fortalecimento da caprinocultura.',
        'arquivo': 'galeria-criacao-caprinos.jpeg',
    },
    {
        'titulo': 'Encontro de capacitação rural',
        'categoria': 'capacitacao',
        'legenda': (
            'Exemplo demonstrativo de encontros e formação dos produtores.'
        ),
        'arquivo': 'galeria-capacitacao-produtores.jpeg',
    },
    {
        'titulo': 'Feira da agricultura familiar',
        'categoria': 'evento',
        'legenda': (
            'Exemplo demonstrativo de comercialização de alimentos da '
            'agricultura familiar.'
        ),
        'arquivo': 'galeria-feira-agricultura-familiar.jpeg',
    },
)


class Command(BaseCommand):
    help = 'Cadastra conteúdo demonstrativo, identificado e seguro para o portal.'

    @transaction.atomic
    def handle(self, *args, **options):
        created = {
            'projetos': 0,
            'noticias': 0,
            'oportunidades': 0,
            'publicacoes': 0,
            'fotos': 0,
        }

        projeto, was_created = ProjetoAcao.objects.get_or_create(
            titulo='Fortalecimento da produção rural',
            is_demo=True,
            defaults={
                'tipo': 'projeto',
                'resumo': (
                    'Iniciativa demonstrativa para apresentar como o portal '
                    'pode divulgar ações de fortalecimento da produção rural.'
                ),
                'descricao': (
                    'Exemplo demonstrativo; não representa um projeto oficial '
                    'cadastrado pela APRAFAP.\n\n'
                    'Objetivos ilustrativos:\n'
                    '- Incentivar a produção agrícola.\n'
                    '- Apoiar agricultores familiares.\n'
                    '- Promover capacitações e orientações.\n'
                    '- Fortalecer a economia rural.'
                ),
                'publicado': True,
            },
        )
        created['projetos'] += was_created
        if not projeto.imagem:
            caminho_imagem = DEMO_IMAGE_DIRECTORY / 'projeto-producao-rural.jpeg'
            with caminho_imagem.open('rb') as imagem:
                projeto.imagem.save(
                    caminho_imagem.name,
                    File(imagem),
                    save=True,
                )

        noticias = (
            {
                'titulo': (
                    'APRAFAP reforça a importância da participação dos '
                    'agricultores familiares'
                ),
                'categoria': 'comunicado',
                'resumo': (
                    'Exemplo demonstrativo de comunicado sobre participação '
                    'e organização dos produtores.'
                ),
                'conteudo': (
                    'Exemplo demonstrativo; não é notícia ou comunicado '
                    'oficial. A participação dos produtores rurais nas '
                    'atividades de uma associação pode contribuir para '
                    'fortalecer a agricultura familiar e ampliar o diálogo '
                    'sobre oportunidades de desenvolvimento em Picuí.'
                ),
            },
            {
                'titulo': 'Capacitação e troca de conhecimentos no campo',
                'categoria': 'capacitacao',
                'resumo': (
                    'Exemplo demonstrativo de conteúdo sobre formação e '
                    'aprendizado entre agricultores.'
                ),
                'conteudo': (
                    'Exemplo demonstrativo; não anuncia uma atividade '
                    'confirmada. A formação de agricultores pode contribuir '
                    'para compartilhar práticas de produção, conhecer '
                    'oportunidades e fortalecer o trabalho coletivo.'
                ),
            },
            {
                'titulo': (
                    'Agricultura familiar fortalece a produção de alimentos'
                ),
                'categoria': 'institucional',
                'resumo': (
                    'Conteúdo ilustrativo sobre a produção e a comercialização '
                    'de alimentos.'
                ),
                'conteudo': (
                    'Exemplo demonstrativo; não corresponde a notícia oficial '
                    'ou atividade confirmada pela APRAFAP. A agricultura '
                    'familiar contribui para a oferta de alimentos e pode '
                    'fortalecer os circuitos locais de comercialização.'
                ),
                'arquivo_imagem': 'galeria-feira-agricultura-familiar.jpeg',
            },
        )
        for noticia_data in noticias:
            noticia, was_created = Noticia.objects.get_or_create(
                titulo=noticia_data['titulo'],
                is_demo=True,
                defaults={
                    **{
                        chave: valor
                        for chave, valor in noticia_data.items()
                        if chave != 'arquivo_imagem'
                    },
                    'publicado': True,
                },
            )
            created['noticias'] += was_created
            arquivo_imagem = noticia_data.get('arquivo_imagem')
            if arquivo_imagem and not noticia.imagem:
                caminho_imagem = DEMO_IMAGE_DIRECTORY / arquivo_imagem
                with caminho_imagem.open('rb') as imagem:
                    noticia.imagem.save(
                        caminho_imagem.name,
                        File(imagem),
                        save=True,
                    )

        oportunidade, was_created = Oportunidade.objects.get_or_create(
            titulo='Programa de incentivo à agricultura familiar',
            is_demo=True,
            defaults={
                'categoria': 'programa',
                'resumo': (
                    'Exemplo demonstrativo de oportunidade para agricultores '
                    'familiares e produtores rurais.'
                ),
                'descricao': (
                    'Exemplo ilustrativo para demonstrar a divulgação de '
                    'programas, editais, chamadas públicas e iniciativas de '
                    'apoio ao setor rural. Não representa programa com '
                    'inscrições abertas.'
                ),
                'publicado': True,
            },
        )
        created['oportunidades'] += was_created

        publicacoes = (
            {
                'titulo': 'Relatório demonstrativo de atividades da associação',
                'categoria': 'institucional',
                'descricao': (
                    'Exemplo demonstrativo de publicação para apresentar '
                    'atividades realizadas durante determinado período. '
                    'Não é relatório oficial e não contém dados reais.'
                ),
            },
            {
                'titulo': 'Prestação de contas demonstrativa',
                'categoria': 'prestacao',
                'descricao': (
                    'Exemplo demonstrativo de documento destinado a apresentar '
                    'informações financeiras e administrativas. Não contém '
                    'valores, comprovantes ou dados financeiros reais.'
                ),
            },
            {
                'titulo': 'Projetos e parcerias demonstrativos',
                'categoria': 'institucional',
                'descricao': (
                    'Exemplo demonstrativo de registro de projetos, convênios, '
                    'parcerias e iniciativas institucionais. Não representa '
                    'uma parceria ou projeto oficial.'
                ),
            },
        )
        for publicacao_data in publicacoes:
            _registro, was_created = (
                PublicacaoTransparencia.objects.get_or_create(
                    titulo=publicacao_data['titulo'],
                    is_demo=True,
                    defaults={
                        **publicacao_data,
                        'publicado': True,
                    },
                )
            )
            created['publicacoes'] += was_created

        for foto_data in GALLERY_DEMOS:
            foto, was_created = FotoGaleria.objects.get_or_create(
                titulo=foto_data['titulo'],
                is_demo=True,
                defaults={
                    'categoria': foto_data['categoria'],
                    'legenda': foto_data['legenda'],
                    'publicado': True,
                },
            )
            created['fotos'] += was_created
            if not foto.imagem:
                caminho_imagem = DEMO_IMAGE_DIRECTORY / foto_data['arquivo']
                with caminho_imagem.open('rb') as imagem:
                    foto.imagem.save(
                        caminho_imagem.name,
                        File(imagem),
                        save=True,
                    )

        self.stdout.write(self.style.SUCCESS(
            'Conteúdo demonstrativo disponível. Novos registros criados: '
            + ', '.join(
                f'{quantidade} {nome}'
                for nome, quantidade in created.items()
            )
            + '.'
        ))

