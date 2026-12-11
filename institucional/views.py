import csv
from decimal import Decimal
from functools import wraps
from io import BytesIO

import qrcode
from qrcode.image.svg import SvgPathImage
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import (
    ProjetoAcaoForm,
    PublicacaoTransparenciaForm,
    SolicitacaoAcessoForm,
)
from .models import ProjetoAcao, PublicacaoTransparencia, SolicitacaoAcesso


def staff_required(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped_view


def superuser_required(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_superuser:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped_view


def home(request):
    ultimas_publicacoes = PublicacaoTransparencia.objects.filter(
        publicado=True
    ).order_by('-id')[:3]
    projetos_acoes = ProjetoAcao.objects.filter(publicado=True)[:6]

    return render(
        request,
        'institucional/home.html',
    {
        'ultimas_publicacoes': ultimas_publicacoes,
        'projetos_acoes': projetos_acoes,
    }
    )


def documentacao(request):
    return render(request, 'institucional/documentacao.html')


def solicitar_acesso(request):
    if request.user.is_authenticated:
        return redirect('gestao_inicio')

    form = SolicitacaoAcessoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(
            request,
            'Solicitação enviada. O acesso à gestão só será liberado '
            'depois da aprovação da associação.',
        )
        return redirect('gestao_login')

    return render(
        request,
        'institucional/solicitar_acesso.html',
        {'form': form},
    )


@login_required(login_url='gestao_login')
@staff_required
def gestao_inicio(request):
    solicitacoes_pendentes = (
        SolicitacaoAcesso.objects.filter(
            usuario__is_active=False,
            usuario__is_staff=False,
            usuario__is_superuser=False,
        ).count()
        if request.user.is_superuser
        else 0
    )
    return render(
        request,
        'institucional/gestao.html',
        {
            'publicacoes': PublicacaoTransparencia.objects.all()[:10],
            'projetos_acoes': ProjetoAcao.objects.all()[:10],
            'solicitacoes_pendentes': solicitacoes_pendentes,
        },
    )


@login_required(login_url='gestao_login')
@superuser_required
def gestao_solicitacoes_acesso(request):
    if request.method == 'POST':
        solicitacao_id = request.POST.get('solicitacao_id', '')
        if not solicitacao_id.isdecimal():
            messages.error(request, 'Solicitação inválida.')
            return redirect('gestao_solicitacoes_acesso')
        solicitacao = get_object_or_404(
            SolicitacaoAcesso.objects.select_related('usuario'),
            pk=solicitacao_id,
            usuario__is_active=False,
            usuario__is_staff=False,
            usuario__is_superuser=False,
        )
        acao = request.POST.get('acao')
        if acao == 'aprovar':
            usuario = solicitacao.usuario
            with transaction.atomic():
                usuario.is_active = True
                usuario.is_staff = True
                usuario.save(update_fields=('is_active', 'is_staff'))
                solicitacao.delete()
            messages.success(
                request,
                f'A conta “{usuario.get_username()}” foi aprovada para a área de gestão.',
            )
        elif acao == 'recusar':
            nome_usuario = solicitacao.usuario.get_username()
            solicitacao.usuario.delete()
            messages.success(
                request,
                f'A solicitação de “{nome_usuario}” foi recusada e a conta removida.',
            )
        else:
            messages.error(request, 'Ação inválida para a solicitação.')
        return redirect('gestao_solicitacoes_acesso')

    solicitacoes = SolicitacaoAcesso.objects.filter(
        usuario__is_active=False,
        usuario__is_staff=False,
        usuario__is_superuser=False,
    ).select_related('usuario')
    return render(
        request,
        'institucional/solicitacoes_acesso.html',
        {'solicitacoes': solicitacoes},
    )


@login_required(login_url='gestao_login')
@staff_required
def gestao_publicacao_nova(request):
    return _salvar_formulario_gestao(
        request,
        PublicacaoTransparenciaForm,
        'institucional/formulario_gestao.html',
        'Cadastrar publicação de transparência',
    )


@login_required(login_url='gestao_login')
@staff_required
def gestao_publicacao_editar(request, pk):
    publicacao = get_object_or_404(PublicacaoTransparencia, pk=pk)
    return _salvar_formulario_gestao(
        request,
        PublicacaoTransparenciaForm,
        'institucional/formulario_gestao.html',
        'Editar publicação de transparência',
        instance=publicacao,
    )


@login_required(login_url='gestao_login')
@staff_required
def gestao_projeto_novo(request):
    return _salvar_formulario_gestao(
        request,
        ProjetoAcaoForm,
        'institucional/formulario_gestao.html',
        'Cadastrar projeto ou ação',
    )


@login_required(login_url='gestao_login')
@staff_required
def gestao_projeto_editar(request, pk):
    projeto = get_object_or_404(ProjetoAcao, pk=pk)
    return _salvar_formulario_gestao(
        request,
        ProjetoAcaoForm,
        'institucional/formulario_gestao.html',
        'Editar projeto ou ação',
        instance=projeto,
    )


def _salvar_formulario_gestao(
    request,
    form_class,
    template_name,
    titulo,
    instance=None,
):
    dados = request.POST if request.method == 'POST' else None
    arquivos = request.FILES if request.method == 'POST' else None
    form = form_class(
        dados,
        arquivos,
        instance=instance,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'As informações foram salvas com sucesso.')
        return redirect('gestao_inicio')

    return render(
        request,
        template_name,
        {
            'form': form,
            'titulo': titulo,
        },
    )


def site_qrcode(request):
    destino = (
    f'{settings.SITE_URL}{reverse("home")}'
    if settings.SITE_URL
    else request.build_absolute_uri(reverse('home'))
    )
    imagem = qrcode.make(
    destino,
    image_factory=SvgPathImage,
    box_size=6,
    border=4,
    )
    arquivo = BytesIO()
    imagem.save(arquivo)
    resposta = HttpResponse(arquivo.getvalue(), content_type='image/svg+xml')
    resposta['Cache-Control'] = 'public, max-age=3600'
    return resposta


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
        'Ícone',
        'Título',
        'Categoria',
        'Descrição',
        'Valor (R$)',
        'Data de recebimento',
        'Órgão / origem',
        'Documento',
    ])

    icones_por_categoria = {
        'financeiro': '💰',
        'maquinario': '🚜',
        'implemento': '🛠️',
        'equipamento': '⚙️',
        'prestacao': '📄',
    }
    for item in publicacoes:
        documento_url = (
            request.build_absolute_uri(item.documento.url) if item.documento else ''
        )
        escritor.writerow([
            icones_por_categoria.get(item.categoria, '📁'),
            _valor_csv(item.titulo),
            _valor_csv(item.get_categoria_display()),
            _valor_csv(item.descricao),
            item.valor if item.valor is not None else '',
            item.data_recebimento.strftime('%d/%m/%Y') if item.data_recebimento else '',
            _valor_csv(item.orgao_responsavel),
            _valor_csv(documento_url),
        ])

    return resposta


def exportar_projetos_acoes(_request):
    resposta = HttpResponse(content_type='text/csv; charset=utf-8')
    resposta['Content-Disposition'] = (
        'attachment; filename="projetos-e-acoes-aprafap.csv"'
    )
    resposta.write('\ufeff')
    escritor = csv.writer(resposta, delimiter=';')
    escritor.writerow([
        'Ícone',
        'Tipo',
        'Título',
        'Resumo',
        'Descrição',
        'Data de início',
        'Data de término',
    ])

    icones_por_tipo = {
        'projeto': '📌',
        'atividade': '🤝',
        'evento': '📅',
    }
    for item in ProjetoAcao.objects.filter(publicado=True):
        escritor.writerow([
            icones_por_tipo.get(item.tipo, '📁'),
            _valor_csv(item.get_tipo_display()),
            _valor_csv(item.titulo),
            _valor_csv(item.resumo),
            _valor_csv(item.descricao),
            item.data_inicio.strftime('%d/%m/%Y') if item.data_inicio else '',
            item.data_fim.strftime('%d/%m/%Y') if item.data_fim else '',
        ])

    return resposta


def _valor_csv(valor):
    texto = '' if valor is None else str(valor)
    if texto.lstrip(' \t\r\n').startswith(('=', '+', '-', '@')):
        return f"'{texto}"
    return texto
