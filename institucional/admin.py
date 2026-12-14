
from django.contrib import admin
from .models import (
    FotoGaleria,
    Noticia,
    Oportunidade,
    ProjetoAcao,
    PublicacaoTransparencia,
)


@admin.register(ProjetoAcao)
class ProjetoAcaoAdmin(admin.ModelAdmin):
    list_display = (
        'titulo',
        'tipo',
        'data_inicio',
        'publicado',
        'is_demo',
        'criado_em',
    )
    list_filter = ('tipo', 'publicado', 'is_demo', 'data_inicio')
    search_fields = ('titulo', 'resumo', 'descricao')
    list_editable = ('publicado',)
    readonly_fields = ('criado_em', 'is_demo')
    fieldsets = (
        ('Informações', {
            'fields': ('titulo', 'tipo', 'resumo', 'descricao'),
        }),
        ('Período', {
            'fields': ('data_inicio', 'data_fim'),
        }),
        ('Publicação', {
            'fields': ('publicado', 'is_demo', 'criado_em'),
        }),
    )
@admin.register(PublicacaoTransparencia)
class PublicacaoTransparenciaAdmin(admin.ModelAdmin):

    list_display = (
        'titulo',
        'categoria',
        'orgao_responsavel',
        'data_recebimento',
        'publicado',
        'is_demo',
    )

    list_filter = (
        'categoria',
        'publicado',
        'is_demo',
        'data_publicacao',
    )

    search_fields = (
        'titulo',
        'descricao',
        'orgao_responsavel',
    )

    list_editable = ('publicado',)

    readonly_fields = ('data_publicacao', 'is_demo')

    fieldsets = (
        ('Informações da publicação', {
            'fields': (
                'titulo',
                'categoria',
                'descricao',
            )
        }),
        ('Dados do recebimento', {
            'fields': (
                'valor',
                'data_recebimento',
                'orgao_responsavel',
            )
        }),
        ('Documentação', {
            'fields': ('documento',)
        }),
        ('Publicação', {
            'fields': (
                'publicado',
                'is_demo',
                'data_publicacao',
            )
        }),
    )


@admin.register(Noticia)
class NoticiaAdmin(admin.ModelAdmin):
    list_display = (
        'titulo',
        'categoria',
        'publicado',
        'is_demo',
        'publicado_em',
    )
    list_filter = ('categoria', 'publicado', 'is_demo')
    search_fields = ('titulo', 'resumo', 'conteudo')
    readonly_fields = ('criado_em', 'publicado_em', 'is_demo')


@admin.register(Oportunidade)
class OportunidadeAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'categoria', 'prazo', 'publicado', 'is_demo')
    list_filter = ('categoria', 'publicado', 'is_demo')
    search_fields = ('titulo', 'resumo', 'descricao')
    readonly_fields = ('criado_em', 'publicado_em', 'is_demo')


@admin.register(FotoGaleria)
class FotoGaleriaAdmin(admin.ModelAdmin):
    list_display = (
        'titulo',
        'categoria',
        'data_registro',
        'publicado',
        'is_demo',
    )
    list_filter = ('categoria', 'publicado', 'is_demo', 'data_registro')
    search_fields = ('titulo', 'legenda')
    readonly_fields = ('criado_em', 'is_demo')
