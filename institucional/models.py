
from django.conf import settings
from django.db import models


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
    data_inicio = models.DateField(blank=True, null=True)
    data_fim = models.DateField(blank=True, null=True)
    publicado = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']
        verbose_name = 'Projeto ou ação'
        verbose_name_plural = 'Projetos e ações'

    def __str__(self):
        return self.titulo


class PublicacaoTransparencia(models.Model):

    CATEGORIAS = [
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
