from urllib.parse import urlsplit

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


MAX_PROJETO_IMAGE_SIZE = 5 * 1024 * 1024
MAX_CONTEUDO_IMAGE_SIZE = 5 * 1024 * 1024
IMAGE_EXTENSIONS = ('jpg', 'jpeg', 'png', 'webp')
VIDEO_HOSTS = {
    'youtube.com',
    'www.youtube.com',
    'm.youtube.com',
    'youtu.be',
    'vimeo.com',
    'www.vimeo.com',
    'player.vimeo.com',
}


def validate_project_image_size(image):
    if image.size > MAX_PROJETO_IMAGE_SIZE:
        raise ValidationError('A foto deve ter no máximo 5 MB.')


def validate_video_url(value):
    try:
        parsed_url = urlsplit(value)
    except ValueError as error:
        raise ValidationError(
            'Informe um link válido do YouTube ou Vimeo.'
        ) from error

    if (
        parsed_url.scheme != 'https'
        or parsed_url.hostname not in VIDEO_HOSTS
    ):
        raise ValidationError(
            'Use um link HTTPS do YouTube ou Vimeo para o vídeo.'
        )


def validate_portal_image_size(image):
    if image.size > MAX_CONTEUDO_IMAGE_SIZE:
        raise ValidationError('A imagem deve ter no máximo 5 MB.')


def validate_https_url(value):
    try:
        parsed_url = urlsplit(value)
    except ValueError as error:
        raise ValidationError('Informe um endereço HTTPS válido.') from error

    if (
        parsed_url.scheme != 'https'
        or not parsed_url.hostname
        or parsed_url.username
        or parsed_url.password
    ):
        raise ValidationError(
            'Use um endereço HTTPS válido, sem usuário ou senha no link.'
        )


class ProjetoAcao(models.Model):
    TIPOS = [
        ('projeto', 'Projeto'),
        ('atividade', 'Atividade'),
        ('evento', 'Evento'),
    ]

    titulo = models.CharField(max_length=180)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    resumo = models.CharField(max_length=280)
    descricao = models.TextField(blank=True)
    imagem = models.ImageField(
        'Foto',
        upload_to='projetos/',
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=('jpg', 'jpeg', 'png', 'webp')
            ),
            validate_project_image_size,
        ],
    )
    video_url = models.URLField(
        'Link do vídeo',
        max_length=500,
        blank=True,
        validators=[validate_video_url],
    )
    data_inicio = models.DateField(blank=True, null=True)
    data_fim = models.DateField(blank=True, null=True)
    publicado = models.BooleanField(default=False)
    is_demo = models.BooleanField(
        'Conteúdo demonstrativo',
        default=False,
        editable=False,
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']
        verbose_name = 'Projeto ou ação'
        verbose_name_plural = 'Projetos e ações'

    def __str__(self):
        return self.titulo


class Noticia(models.Model):
    CATEGORIAS = [
        ('comunicado', 'Comunicado'),
        ('reuniao', 'Reunião'),
        ('evento', 'Evento'),
        ('capacitacao', 'Curso e capacitação'),
        ('institucional', 'Institucional'),
    ]

    titulo = models.CharField(max_length=180)
    categoria = models.CharField(max_length=24, choices=CATEGORIAS)
    resumo = models.CharField(max_length=280)
    conteudo = models.TextField()
    imagem = models.ImageField(
        'Imagem (opcional)',
        upload_to='noticias/',
        blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=IMAGE_EXTENSIONS),
            validate_portal_image_size,
        ],
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    publicado_em = models.DateTimeField(blank=True, null=True, editable=False)
    publicado = models.BooleanField(default=False)
    is_demo = models.BooleanField(
        'Conteúdo demonstrativo',
        default=False,
        editable=False,
    )

    class Meta:
        ordering = ['-publicado_em', '-criado_em']
        verbose_name = 'Notícia ou comunicado'
        verbose_name_plural = 'Notícias e comunicados'

    def save(self, *args, **kwargs):
        if self.publicado and not self.publicado_em:
            self.publicado_em = timezone.now()
        elif not self.publicado:
            self.publicado_em = None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.titulo


class Oportunidade(models.Model):
    CATEGORIAS = [
        ('curso', 'Cursos e capacitações'),
        ('programa', 'Programas de incentivo'),
        ('edital', 'Editais e chamadas públicas'),
        ('evento', 'Eventos'),
        ('comercializacao', 'Comercialização'),
        ('outro', 'Outra oportunidade'),
    ]

    titulo = models.CharField(max_length=180)
    categoria = models.CharField(max_length=24, choices=CATEGORIAS)
    resumo = models.CharField(max_length=280)
    descricao = models.TextField()
    prazo = models.DateField(blank=True, null=True)
    link_inscricao = models.URLField(
        'Link externo seguro (HTTPS)',
        max_length=500,
        blank=True,
        validators=[validate_https_url],
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    publicado_em = models.DateTimeField(blank=True, null=True, editable=False)
    publicado = models.BooleanField(default=False)
    is_demo = models.BooleanField(
        'Conteúdo demonstrativo',
        default=False,
        editable=False,
    )

    class Meta:
        ordering = ['prazo', '-criado_em']
        verbose_name = 'Oportunidade'
        verbose_name_plural = 'Oportunidades'

    def save(self, *args, **kwargs):
        if self.publicado and not self.publicado_em:
            self.publicado_em = timezone.now()
        elif not self.publicado:
            self.publicado_em = None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.titulo


class FotoGaleria(models.Model):
    CATEGORIAS = [
        ('atividade', 'Atividade'),
        ('reuniao', 'Reunião'),
        ('evento', 'Evento'),
        ('visita', 'Visita técnica'),
        ('capacitacao', 'Curso e capacitação'),
        ('equipamento', 'Entrega ou uso de equipamento'),
    ]

    titulo = models.CharField(max_length=180)
    categoria = models.CharField(max_length=24, choices=CATEGORIAS)
    legenda = models.CharField(max_length=280, blank=True)
    imagem = models.ImageField(
        upload_to='galeria/',
        validators=[
            FileExtensionValidator(allowed_extensions=IMAGE_EXTENSIONS),
            validate_portal_image_size,
        ],
    )
    data_registro = models.DateField(default=timezone.localdate)
    criado_em = models.DateTimeField(auto_now_add=True)
    publicado = models.BooleanField(default=False)
    is_demo = models.BooleanField(
        'Conteúdo demonstrativo',
        default=False,
        editable=False,
    )

    class Meta:
        ordering = ['-data_registro', '-criado_em']
        verbose_name = 'Foto da galeria'
        verbose_name_plural = 'Galeria de atividades'

    def __str__(self):
        return self.titulo


class PublicacaoTransparencia(models.Model):

    CATEGORIAS = [
        ('institucional', 'Documentos institucionais'),
        ('financeiro', 'Recursos financeiros'),
        ('maquinario', 'Maquinários agrícolas'),
        ('implemento', 'Implementos agrícolas'),
        ('equipamento', 'Equipamentos'),
        ('prestacao', 'Prestação de contas'),
    ]

    titulo = models.CharField(max_length=200)

    categoria = models.CharField(
        max_length=30,
        choices=CATEGORIAS
    )

    descricao = models.TextField()

    valor = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )

    data_recebimento = models.DateField(
        blank=True,
        null=True
    )

    orgao_responsavel = models.CharField(
        max_length=200,
        blank=True
    )

    documento = models.FileField(
        upload_to='transparencia/',
        blank=True,
        null=True
    )

    data_publicacao = models.DateTimeField(
        auto_now_add=True
    )

    publicado = models.BooleanField(default=False)
    is_demo = models.BooleanField(
        'Conteúdo demonstrativo',
        default=False,
        editable=False,
    )

    class Meta:
        ordering = ['-data_publicacao']
        verbose_name = 'Publicação de Transparência'
        verbose_name_plural = 'Publicações de Transparência'

    def __str__(self):
        return self.titulo


class SolicitacaoAcesso(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='solicitacao_acesso',
    )
    solicitada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['solicitada_em']
        verbose_name = 'Solicitação de acesso'
        verbose_name_plural = 'Solicitações de acesso'

    def __str__(self):
        return f'Solicitação de {self.usuario.get_username()}'
