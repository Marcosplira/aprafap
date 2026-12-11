import csv
from decimal import Decimal

from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse

from .models import PublicacaoTransparencia


def home(request):
    ultimas_publicacoes = PublicacaoTransparencia.objects.filter(
        publicado=True
    ).order_by('-id')[:3]

    return render(
        request,
        'institucional/home.html',
        {'ultimas_publicacoes': ultimas_publicacoes}
    )

def transparencia(request):
    todas_publicacoes = PublicacaoTransparencia.objects.filter(publicado=True)
    publicacoes = todas_publicacoes

    categoria = request.GET.get('categoria', '').strip()
    busca = request.GET.get('busca', '').strip()

    if categoria:
        publicacoes = publicacoes.filter(categoria=categoria)

    if busca:
        publicacoes = publicacoes.filter(
            Q(titulo__icontains=busca) | Q(descricao__icontains=busca)
        )

    total_publicacoes = todas_publicacoes.count()
    totais = todas_publicacoes.aggregate(
        valor_total=Sum('valor'),
        publicacoes_bens=Count(
            'id',
            filter=Q(categoria__in=('maquinario', 'implemento', 'equipamento')),
        ),
        documentos=Count('documento', filter=~Q(documento='')),
    )
    contagem_por_categoria = dict(
        todas_publicacoes.values('categoria')
        .annotate(total=Count('id'))
        .values_list('categoria', 'total')
    )
    resumo_categorias = [
        {
            'nome': nome,
            'total': contagem_por_categoria.get(valor, 0),
            'percentual': round(
                contagem_por_categoria.get(valor, 0) * 100 / total_publicacoes
            ) if total_publicacoes else 0,
        }
        for valor, nome in PublicacaoTransparencia.CATEGORIAS
        if contagem_por_categoria.get(valor, 0)
    ]

    parametros_exportacao = request.GET.copy()
    exportar_url = reverse('transparencia_exportar')
    if parametros_exportacao:
        exportar_url = f'{exportar_url}?{parametros_exportacao.urlencode()}'

    return render(
        request,
        'institucional/transparencia.html',
        {
            'publicacoes': publicacoes,
            'categorias': PublicacaoTransparencia.CATEGORIAS,
            'categoria_atual': categoria or '',
            'busca_atual': busca or '',
            'dashboard': {
                'total_publicacoes': total_publicacoes,
                'valor_total': totais['valor_total'] or Decimal('0.00'),
                'publicacoes_bens': totais['publicacoes_bens'],
                'documentos': totais['documentos'],
            },
            'resumo_categorias': resumo_categorias,
            'exportar_url': exportar_url,
        }
    )


def exportar_transparencia(request):
    publicacoes = PublicacaoTransparencia.objects.filter(publicado=True)
    categoria = request.GET.get('categoria', '').strip()
    busca = request.GET.get('busca', '').strip()

    if categoria:
        publicacoes = publicacoes.filter(categoria=categoria)
    if busca:
        publicacoes = publicacoes.filter(
            Q(titulo__icontains=busca) | Q(descricao__icontains=busca)
        )

    resposta = HttpResponse(content_type='text/csv; charset=utf-8')
    resposta['Content-Disposition'] = (
        'attachment; filename="relatorio-transparencia-aprafap.csv"'
    )
    resposta.write('\ufeff')
    escritor = csv.writer(resposta, delimiter=';')
    escritor.writerow([
        'Título',
        'Categoria',
        'Descrição',
        'Valor (R$)',
        'Data de recebimento',
        'Órgão / origem',
        'Documento',
    ])

    for item in publicacoes:
        documento_url = (
            request.build_absolute_uri(item.documento.url) if item.documento else ''
        )
        escritor.writerow([
            _valor_csv(item.titulo),
            _valor_csv(item.get_categoria_display()),
            _valor_csv(item.descricao),
            item.valor if item.valor is not None else '',
            item.data_recebimento.strftime('%d/%m/%Y') if item.data_recebimento else '',
            _valor_csv(item.orgao_responsavel),
            _valor_csv(documento_url),
        ])

    return resposta


def _valor_csv(valor):
    texto = '' if valor is None else str(valor)
    if texto.lstrip(' \t\r\n').startswith(('=', '+', '-', '@')):
        return f"'{texto}"
    return texto
