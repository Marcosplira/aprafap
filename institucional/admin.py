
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
    list_display = ('titulo', 'tipo', 'data_inicio', 'publicado', 'criado_em')
    list_filter = ('tipo', 'publicado', 'data_inicio')
    search_fields = ('titulo', 'resumo', 'descricao')
    list_editable = ('publicado',)
    readonly_fields = ('criado_em',)
    fieldsets = (
        ('Informações', {
            'fields': ('titulo', 'tipo', 'resumo', 'descricao'),
        }),
        ('Período', {
            'fields': ('data_inicio', 'data_fim'),
        }),
        ('Publicação', {
            'fields': ('publicado', 'criado_em'),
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
    )

    list_filter = (
        'categoria',
        'publicado',
        'data_publicacao',
    )

    search_fields = (
        'titulo',
        'descricao',
        'orgao_responsavel',
    )

    list_editable = ('publicado',)

    readonly_fields = ('data_publicacao',)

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
                'data_publicacao',
            )
        }),
    )


@admin.register(Noticia)
class NoticiaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'categoria', 'publicado', 'publicado_em')
    list_filter = ('categoria', 'publicado')
    search_fields = ('titulo', 'resumo', 'conteudo')
    readonly_fields = ('criado_em', 'publicado_em')


@admin.register(Oportunidade)
class OportunidadeAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'categoria', 'prazo', 'publicado')
    list_filter = ('categoria', 'publicado')
    search_fields = ('titulo', 'resumo', 'descricao')
    readonly_fields = ('criado_em', 'publicado_em')


@admin.register(FotoGaleria)
class FotoGaleriaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'categoria', 'data_registro', 'publicado')
    list_filter = ('categoria', 'publicado', 'data_registro')
    search_fields = ('titulo', 'legenda')
    readonly_fields = ('criado_em',)
