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
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, F, Q, Sum
from django.db.models.functions import Coalesce
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .forms import (
    FotoGaleriaForm,
    NoticiaForm,
    OportunidadeForm,
    ProjetoAcaoForm,
    PublicacaoTransparenciaForm,
    SolicitacaoAcessoForm,
)
from .models import (
    FotoGaleria,
    Noticia,
    Oportunidade,
    ProjetoAcao,
    PublicacaoTransparencia,
    SolicitacaoAcesso,
)


CONTEUDOS_GESTAO = {
    'noticias': {
        'form': NoticiaForm,
        'model': Noticia,
        'titulo': 'Notícia ou comunicado',
    },
    'oportunidades': {
        'form': OportunidadeForm,
        'model': Oportunidade,
        'titulo': 'Oportunidade para agricultores',
    },
    'galeria': {
        'form': FotoGaleriaForm,
        'model': FotoGaleria,
        'titulo': 'Foto da galeria',
    },
}


def _publicados_ou_demonstrativos(queryset):
    publicados = queryset.filter(publicado=True)
    registros_reais = publicados.filter(is_demo=False)
    if registros_reais.exists():
        return registros_reais
    return publicados.filter(is_demo=True)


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
    hoje = timezone.localdate()
    ultimas_publicacoes = _publicados_ou_demonstrativos(
        PublicacaoTransparencia.objects.all()
    ).order_by('-id')[:3]
    projetos_acoes = _publicados_ou_demonstrativos(
        ProjetoAcao.objects.all()
    )[:6]
    noticias = _publicados_ou_demonstrativos(
        Noticia.objects.all()
    )[:3]
    oportunidades = (
        _publicados_ou_demonstrativos(Oportunidade.objects.all())
        .filter(Q(prazo__isnull=True) | Q(prazo__gte=hoje))
        .order_by(F('prazo').asc(nulls_last=True), '-publicado_em')[:4]
    )
    fotos_galeria = _publicados_ou_demonstrativos(
        FotoGaleria.objects.all()
    )[:8]
    assistant_public_items = {
        'news': [
            {
                'title': item.titulo,
                'summary': item.resumo,
                'url': reverse('noticia_publica', args=[item.pk]),
                'isDemo': item.is_demo,
            }
            for item in noticias
        ],
        'opportunities': [
            {
                'title': item.titulo,
                'summary': item.resumo,
                'url': reverse('oportunidade_publica', args=[item.pk]),
                'deadline': item.prazo.strftime('%d/%m/%Y') if item.prazo else '',
                'isDemo': item.is_demo,
            }
            for item in oportunidades
        ],
        'projects': [
            {
                'title': item.titulo,
                'summary': item.resumo,
                'url': reverse('projeto_publico', args=[item.pk]),
                'isDemo': item.is_demo,
            }
            for item in projetos_acoes
        ],
        'publications': [
            {
                'title': item.titulo,
                'category': item.get_categoria_display(),
                'url': reverse('transparencia'),
                'isDemo': item.is_demo,
            }
            for item in ultimas_publicacoes
        ],
        'gallery': [
            {
                'title': item.titulo,
                'url': reverse('home') + '#galeria',
                'isDemo': item.is_demo,
            }
            for item in fotos_galeria
        ],
        'galleryCount': _publicados_ou_demonstrativos(
            FotoGaleria.objects.all()
        ).count(),
        'galleryIsDemo': not FotoGaleria.objects.filter(
            publicado=True,
            is_demo=False,
        ).exists(),
    }

    return render(
        request,
        'institucional/home.html',
        {
            'ultimas_publicacoes': ultimas_publicacoes,
            'projetos_acoes': projetos_acoes,
            'noticias': noticias,
            'oportunidades': oportunidades,
            'fotos_galeria': fotos_galeria,
            'hoje': hoje,
            'indicadores_publicos': {
                'projetos': ProjetoAcao.objects.filter(
                    publicado=True,
                    is_demo=False,
                    tipo='projeto',
                ).count(),
                'atividades': ProjetoAcao.objects.filter(
                    publicado=True,
                    is_demo=False,
                    tipo__in=('atividade', 'evento'),
                ).count(),
                'publicacoes': PublicacaoTransparencia.objects.filter(
                    publicado=True,
                    is_demo=False,
                ).count(),
                'noticias': Noticia.objects.filter(
                    publicado=True,
                    is_demo=False,
                ).count(),
            },
            'assistant_public_items': assistant_public_items,
        },
    )


def documentacao(request):
    return render(request, 'institucional/documentacao.html')


@require_GET
def apresentacao_cliente(request):
    arquivo = settings.BASE_DIR / 'APRESENTACAO_CLIENTE.html'
    return FileResponse(
        arquivo.open('rb'),
        content_type='text/html; charset=utf-8',
    )


@require_GET
def noticia_publica(request, pk):
    noticia = get_object_or_404(Noticia, pk=pk, publicado=True)
    return render(
        request,
        'institucional/noticia_publica.html',
        {
            'noticia': noticia,
            'whatsapp_text': (
                f'{noticia.titulo} — {request.build_absolute_uri()}'
            ),
        },
    )


@require_GET
def oportunidade_publica(request, pk):
    oportunidade = get_object_or_404(
        Oportunidade,
        pk=pk,
        publicado=True,
    )
    return render(
        request,
        'institucional/oportunidade_publica.html',
        {'oportunidade': oportunidade},
    )


@require_GET
def imagem_noticia(request, pk):
    noticia = get_object_or_404(Noticia, pk=pk, publicado=True)
    return _resposta_imagem_publica(noticia.imagem)


@require_GET
def imagem_galeria(request, pk):
    foto = get_object_or_404(FotoGaleria, pk=pk, publicado=True)
    return _resposta_imagem_publica(foto.imagem)


def _resposta_imagem_publica(imagem):
    if not imagem:
        raise Http404

    resposta = FileResponse(imagem.open('rb'))
    resposta['X-Content-Type-Options'] = 'nosniff'
    resposta['Cache-Control'] = 'no-store'
    return resposta


@require_GET
def documento_publicacao(request, pk):
    publicacao = get_object_or_404(
        PublicacaoTransparencia,
        pk=pk,
        publicado=True,
    )
    if not publicacao.documento:
        raise Http404

    response = FileResponse(
        publicacao.documento.open('rb'),
        as_attachment=True,
    )
    response['X-Content-Type-Options'] = 'nosniff'
    response['Cache-Control'] = 'no-store'
    return response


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
    hoje = timezone.localdate()
    publicacoes_reais = PublicacaoTransparencia.objects.filter(is_demo=False)
    projetos_reais = ProjetoAcao.objects.filter(is_demo=False)
    publicacoes_stats = publicacoes_reais.aggregate(
        total=Count('pk'),
        publicadas=Count('pk', filter=Q(publicado=True)),
        rascunhos=Count('pk', filter=Q(publicado=False)),
        valor_publicado=Sum('valor', filter=Q(publicado=True)),
    )
    projetos_stats = projetos_reais.aggregate(
        total=Count('pk'),
        publicados=Count('pk', filter=Q(publicado=True)),
        rascunhos=Count('pk', filter=Q(publicado=False)),
    )
    total_registros = publicacoes_stats['total'] + projetos_stats['total']
    total_publicados = (
        publicacoes_stats['publicadas'] + projetos_stats['publicados']
    )
    total_rascunhos = (
        publicacoes_stats['rascunhos'] + projetos_stats['rascunhos']
    )
    total_documentos = publicacoes_reais.exclude(
        documento=''
    ).count()
    valor_publicado = (
        publicacoes_stats['valor_publicado'] or Decimal('0.00')
    )

    categorias_registradas = {
        item['categoria']: item['total']
        for item in publicacoes_reais.values('categoria').annotate(
            total=Count('pk')
        )
    }
    cores_categorias = (
        '#15803d',
        '#059669',
        '#0d9488',
        '#ca8a04',
        '#ea580c',
        '#2563eb',
    )
    categorias_publicacoes = [
        {
            'nome': nome,
            'total': categorias_registradas.get(valor, 0),
            'cor_grafico': cores_categorias[indice],
            'percentual': _percentual(
                categorias_registradas.get(valor, 0),
                publicacoes_stats['total'],
            ),
        }
        for indice, (valor, nome) in enumerate(
            PublicacaoTransparencia.CATEGORIAS
        )
    ]

    tipos_registrados = {
        item['tipo']: item['total']
        for item in projetos_reais.values('tipo').annotate(
            total=Count('pk')
        )
    }
    tipos_projetos = [
        {
            'nome': nome,
            'total': tipos_registrados.get(valor, 0),
            'percentual': _percentual(
                tipos_registrados.get(valor, 0),
                projetos_stats['total'],
            ),
        }
        for valor, nome in ProjetoAcao.TIPOS
    ]

    status_registros = [
        {
            'nome': 'Publicados',
            'total': total_publicados,
            'percentual': _percentual(total_publicados, total_registros),
            'cor_grafico': '#15803d',
        },
        {
            'nome': 'Em rascunho',
            'total': total_rascunhos,
            'percentual': _percentual(total_rascunhos, total_registros),
            'cor_grafico': '#f59e0b',
        },
    ]
    status_gradiente = _gradiente_pizza(status_registros)
    categorias_gradiente = _gradiente_pizza(categorias_publicacoes)

    if not total_registros:
        resumo_automatico = (
            'Ainda não há publicações, projetos ou ações cadastrados.'
        )
        recomendacao = (
            'Comece cadastrando uma iniciativa ou publicação oficial. Revise '
            'as informações antes de marcar o registro como publicado.'
        )
    else:
        resumo_partes = [
            (
                'O painel reúne '
                f'{_quantidade(publicacoes_stats["total"], "publicação", "publicações")} '
                'e '
                f'{_quantidade(projetos_stats["total"], "projeto ou ação", "projetos ou ações")}.'
            ),
            (
                'Situação: '
                f'{_quantidade(total_publicados, "registro publicado", "registros publicados")}; '
                f'{_quantidade(total_rascunhos, "registro em rascunho", "registros em rascunho")}.'
            ),
        ]
        total_categoria = max(categorias_registradas.values(), default=0)
        if total_categoria:
            categorias_em_destaque = [
                nome
                for valor, nome in PublicacaoTransparencia.CATEGORIAS
                if categorias_registradas.get(valor) == total_categoria
            ]
            if len(categorias_em_destaque) == 1:
                resumo_partes.append(
                    f'Categoria de publicação mais frequente: '
                    f'{categorias_em_destaque[0]} '
                    f'({_quantidade(total_categoria, "publicação", "publicações")}).'
                )
            else:
                resumo_partes.append(
                    f'Empate entre categorias de publicação: '
                    f'{", ".join(categorias_em_destaque)} '
                    f'({_quantidade(total_categoria, "publicação", "publicações")} em cada).'
                )
        total_tipo = max(tipos_registrados.values(), default=0)
        if total_tipo:
            tipos_em_destaque = [
                nome
                for valor, nome in ProjetoAcao.TIPOS
                if tipos_registrados.get(valor) == total_tipo
            ]
            if len(tipos_em_destaque) == 1:
                resumo_partes.append(
                    f'Tipo de projeto/ação mais frequente: '
                    f'{tipos_em_destaque[0]} '
                    f'({_quantidade(total_tipo, "cadastro", "cadastros")}).'
                )
            else:
                resumo_partes.append(
                    f'Tipos de projeto/ação empatados: '
                    f'{", ".join(tipos_em_destaque)} '
                    f'({_quantidade(total_tipo, "cadastro", "cadastros")} cada).'
                )
        if total_documentos:
            resumo_partes.append(
                'Há '
                f'{_quantidade(total_documentos, "documento anexado", "documentos anexados")} '
                'às publicações.'
            )
        else:
            resumo_partes.append(
                'Ainda não há documentos anexados às publicações.'
            )

        resumo_partes.append(
            'Valor informado em publicações publicadas: '
            f'R$ {_formatar_moeda(valor_publicado)}. '
            'Esse total não representa saldo bancário.'
        )
        resumo_automatico = ' '.join(resumo_partes)

        if total_rascunhos:
            total_rascunhos_texto = _quantidade(
                total_rascunhos,
                'rascunho',
                'rascunhos',
            )
            recomendacao = (
                f'Revise {total_rascunhos_texto}: '
                'confira títulos, datas e documentos e publique somente '
                'informações verificadas.'
            )
        elif not publicacoes_stats['total']:
            recomendacao = (
                'Não há publicações de transparência. Se houver recursos, '
                'prestação de contas ou documentos oficiais para divulgar, '
                'cadastre-os após conferir as informações.'
            )
        elif not projetos_stats['total']:
            recomendacao = (
                'Ainda não há projetos ou ações cadastrados. Registre as '
                'iniciativas confirmadas que a associação deseja divulgar.'
            )
        elif not total_documentos:
            recomendacao = (
                'Não há documentos anexados. Inclua comprovantes nas '
                'publicações quando forem aplicáveis e autorizados para '
                'divulgação.'
            )
        else:
            recomendacao = (
                'Os cadastros estão publicados e documentados. Continue '
                'revisando datas, descrições e arquivos para manter o portal '
                'atualizado.'
            )

    solicitacoes_pendentes = (
        SolicitacaoAcesso.objects.filter(
            usuario__is_active=False,
            usuario__is_staff=False,
            usuario__is_superuser=False,
        ).count()
        if request.user.is_superuser
        else 0
    )
    proximas_iniciativas = (
        ProjetoAcao.objects.filter(
            Q(data_inicio__gte=hoje) | Q(data_fim__gte=hoje),
            is_demo=False,
        )
        .order_by(Coalesce('data_inicio', 'data_fim'), 'titulo')[:6]
    )
    return render(
        request,
        'institucional/gestao.html',
        {
            'publicacoes': publicacoes_reais[:10],
            'projetos_acoes': projetos_reais[:10],
            'proximas_iniciativas': proximas_iniciativas,
            'hoje': hoje,
            'solicitacoes_pendentes': solicitacoes_pendentes,
            'dashboard': {
                'total_registros': total_registros,
                'publicacoes': publicacoes_stats['total'],
                'projetos_acoes': projetos_stats['total'],
                'publicados': total_publicados,
                'rascunhos': total_rascunhos,
                'documentos': total_documentos,
                'valor_publicado': valor_publicado,
                'resumo_automatico': resumo_automatico,
                'recomendacao': recomendacao,
                'status_registros': status_registros,
                'status_gradiente': status_gradiente,
                'categorias_publicacoes': categorias_publicacoes,
                'categorias_gradiente': categorias_gradiente,
                'tipos_projetos': tipos_projetos,
            },
        },
    )


@login_required(login_url='gestao_login')
@staff_required
def gestao_conteudos(request):
    return render(
        request,
        'institucional/gestao_conteudos.html',
        {
            'noticias': Paginator(
                Noticia.objects.filter(is_demo=False),
                8,
            ).get_page(request.GET.get('noticias_page')),
            'oportunidades': Paginator(
                Oportunidade.objects.filter(is_demo=False),
                8,
            ).get_page(request.GET.get('oportunidades_page')),
            'fotos_galeria': Paginator(
                FotoGaleria.objects.filter(is_demo=False),
                8,
            ).get_page(request.GET.get('galeria_page')),
            'totais': {
                'noticias': Noticia.objects.filter(is_demo=False).count(),
                'oportunidades': Oportunidade.objects.filter(
                    is_demo=False
                ).count(),
                'fotos': FotoGaleria.objects.filter(is_demo=False).count(),
            },
        },
    )


@login_required(login_url='gestao_login')
@staff_required
def gestao_conteudo_novo(request, tipo):
    conteudo = _configurar_tipo_conteudo(tipo)
    return _salvar_conteudo_gestao(request, tipo, conteudo)


@login_required(login_url='gestao_login')
@staff_required
def gestao_conteudo_editar(request, tipo, pk):
    conteudo = _configurar_tipo_conteudo(tipo)
    registro = get_object_or_404(conteudo['model'], pk=pk)
    return _salvar_conteudo_gestao(
        request,
        tipo,
        conteudo,
        instance=registro,
    )


@login_required(login_url='gestao_login')
@staff_required
@require_POST
def gestao_conteudo_excluir(request, tipo, pk):
    conteudo = _configurar_tipo_conteudo(tipo)
    registro = get_object_or_404(conteudo['model'], pk=pk)
    titulo = registro.titulo
    registro.delete()
    messages.success(request, f'“{titulo}” foi excluído.')
    return redirect('gestao_conteudos')


def _configurar_tipo_conteudo(tipo):
    conteudo = CONTEUDOS_GESTAO.get(tipo)
    if conteudo is None:
        raise Http404
    return conteudo


def _salvar_conteudo_gestao(request, tipo, conteudo, instance=None):
    form = conteudo['form'](
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
        instance=instance,
    )
    if request.method == 'POST' and form.is_valid():
        registro = form.save()
        messages.success(
            request,
            f'“{registro.titulo}” foi salvo com sucesso.',
        )
        return redirect('gestao_conteudos')

    titulo = (
        f'Editar {conteudo["titulo"].lower()}'
        if instance
        else f'Cadastrar {conteudo["titulo"].lower()}'
    )
    return render(
        request,
        'institucional/formulario_gestao.html',
        {
            'form': form,
            'titulo': titulo,
            'url_cancelar': reverse('gestao_conteudos'),
        },
    )


@login_required(login_url='gestao_login')
@staff_required
def gestao_projetos(request):
    busca = request.GET.get('q', '').strip()
    status = request.GET.get('status', 'todos')
    tipo = request.GET.get('tipo', 'todos')

    projetos = ProjetoAcao.objects.filter(is_demo=False)
    if status == 'publicados':
        projetos = projetos.filter(publicado=True)
    elif status == 'rascunhos':
        projetos = projetos.filter(publicado=False)
    else:
        status = 'todos'

    tipos_validos = {valor for valor, _nome in ProjetoAcao.TIPOS}
    if tipo not in tipos_validos:
        tipo = 'todos'
    else:
        projetos = projetos.filter(tipo=tipo)

    if busca:
        projetos = projetos.filter(
            Q(titulo__icontains=busca)
            | Q(resumo__icontains=busca)
            | Q(descricao__icontains=busca)
        )

    totais = ProjetoAcao.objects.filter(is_demo=False).aggregate(
        total=Count('pk'),
        publicados=Count('pk', filter=Q(publicado=True)),
        rascunhos=Count('pk', filter=Q(publicado=False)),
    )
    pagina = Paginator(projetos, 25).get_page(request.GET.get('page'))

    return render(
        request,
        'institucional/gestao_projetos.html',
        {
            'projetos': pagina,
            'busca': busca,
            'status_selecionado': status,
            'tipo_selecionado': tipo,
            'tipos': ProjetoAcao.TIPOS,
            'totais': totais,
        },
    )


@login_required(login_url='gestao_login')
@staff_required
@require_GET
def gestao_projetos_etiquetas(request):
    return render(
        request,
        'institucional/gestao_projetos_etiquetas.html',
        {
            'projetos': ProjetoAcao.objects.filter(
                publicado=True,
                is_demo=False,
            )
        },
    )


@login_required(login_url='gestao_login')
@staff_required
def gestao_publicacoes(request):
    busca = request.GET.get('q', '').strip()
    status = request.GET.get('status', 'todos')
    categoria = request.GET.get('categoria', 'todas')

    publicacoes = PublicacaoTransparencia.objects.filter(is_demo=False)
    if status == 'publicadas':
        publicacoes = publicacoes.filter(publicado=True)
    elif status == 'rascunhos':
        publicacoes = publicacoes.filter(publicado=False)
    else:
        status = 'todos'

    categorias_validas = {
        valor for valor, _nome in PublicacaoTransparencia.CATEGORIAS
    }
    if categoria not in categorias_validas:
        categoria = 'todas'
    else:
        publicacoes = publicacoes.filter(categoria=categoria)

    if busca:
        publicacoes = publicacoes.filter(
            Q(titulo__icontains=busca)
            | Q(descricao__icontains=busca)
            | Q(orgao_responsavel__icontains=busca)
        )

    totais = PublicacaoTransparencia.objects.filter(is_demo=False).aggregate(
        total=Count('pk'),
        publicadas=Count('pk', filter=Q(publicado=True)),
        rascunhos=Count('pk', filter=Q(publicado=False)),
    )
    pagina = Paginator(publicacoes, 25).get_page(request.GET.get('page'))

    return render(
        request,
        'institucional/gestao_publicacoes.html',
        {
            'publicacoes': pagina,
            'busca': busca,
            'status_selecionado': status,
            'categoria_selecionada': categoria,
            'categorias': PublicacaoTransparencia.CATEGORIAS,
            'totais': totais,
        },
    )


@require_GET
def projeto_qrcode(request, pk):
    projeto = get_object_or_404(
        ProjetoAcao,
        pk=pk,
        publicado=True,
        is_demo=False,
    )
    destino = (
        f'{settings.SITE_URL}{reverse("projeto_publico", args=[projeto.pk])}'
        if settings.SITE_URL
        else request.build_absolute_uri(
            reverse('projeto_publico', args=[projeto.pk])
        )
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


@require_GET
def projeto_publico(request, pk):
    projeto = get_object_or_404(ProjetoAcao, pk=pk, publicado=True)
    return render(
        request,
        'institucional/projeto_publico.html',
        {'projeto': projeto},
    )


def _percentual(valor, total):
    return round(valor * 100 / total) if total else 0


def _quantidade(valor, singular, plural):
    return f'{valor} {singular if valor == 1 else plural}'


def _formatar_moeda(valor):
    return f'{valor:,.2f}'.translate(str.maketrans({',': '.', '.': ','}))


def _gradiente_pizza(itens):
    total = sum(item['total'] for item in itens)
    if not total:
        return 'conic-gradient(#e5e7eb 0% 100%)'

    fatias = [item for item in itens if item['total']]
    partes = []
    inicio = 0.0
    for indice, item in enumerate(fatias):
        fim = (
            100.0
            if indice == len(fatias) - 1
            else inicio + item['total'] * 100 / total
        )
        partes.append(
            f'{item["cor_grafico"]} {inicio:.2f}% {fim:.2f}%'
        )
        inicio = fim
    return f'conic-gradient({", ".join(partes)})'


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
@require_POST
def gestao_publicacao_excluir(request, pk):
    publicacao = get_object_or_404(PublicacaoTransparencia, pk=pk)
    titulo = publicacao.titulo
    publicacao.delete()
    messages.success(request, f'A publicação “{titulo}” foi excluída.')
    return redirect('gestao_inicio')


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


@login_required(login_url='gestao_login')
@staff_required
@require_POST
def gestao_projeto_excluir(request, pk):
    projeto = get_object_or_404(ProjetoAcao, pk=pk)
    titulo = projeto.titulo
    projeto.delete()
    messages.success(request, f'O projeto ou ação “{titulo}” foi excluído.')
    return redirect('gestao_inicio')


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
    publicacoes_publicas = PublicacaoTransparencia.objects.filter(
        publicado=True
    )
    publicacoes_reais = publicacoes_publicas.filter(is_demo=False)
    demonstracoes_visiveis = not publicacoes_reais.exists()
    todas_publicacoes = (
        publicacoes_publicas.filter(is_demo=True)
        if demonstracoes_visiveis
        else publicacoes_reais
    )
    publicacoes = todas_publicacoes
    totais_reais = publicacoes_reais

    categoria = request.GET.get('categoria', '').strip()
    busca = request.GET.get('busca', '').strip()

    if categoria:
        publicacoes = publicacoes.filter(categoria=categoria)

    if busca:
        publicacoes = publicacoes.filter(
            Q(titulo__icontains=busca) | Q(descricao__icontains=busca)
        )

    total_publicacoes = totais_reais.count()
    totais = totais_reais.aggregate(
        valor_total=Sum('valor'),
        publicacoes_bens=Count(
            'id',
            filter=Q(categoria__in=('maquinario', 'implemento', 'equipamento')),
        ),
        documentos=Count('documento', filter=~Q(documento='')),
    )
    contagem_por_categoria = dict(
        totais_reais.values('categoria')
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
            'demonstracoes_visiveis': demonstracoes_visiveis,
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
    publicacoes = PublicacaoTransparencia.objects.filter(
        publicado=True,
        is_demo=False,
    )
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
        'institucional': '📁',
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
    for item in ProjetoAcao.objects.filter(
        publicado=True,
        is_demo=False,
    ):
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
