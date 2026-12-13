from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('documentacao/', views.documentacao, name='documentacao'),
    path('qrcode/', views.site_qrcode, name='site_qrcode'),
    path(
        'gestao/entrar/',
        auth_views.LoginView.as_view(
            template_name='institucional/login_gestao.html',
            redirect_authenticated_user=True,
            next_page=reverse_lazy('gestao_inicio'),
        ),
        name='gestao_login',
    ),
    path(
        'gestao/cadastrar-acesso/',
        views.solicitar_acesso,
        name='gestao_solicitar_acesso',
    ),
    path('gestao/', views.gestao_inicio, name='gestao_inicio'),
    path(
        'gestao/projetos/',
        views.gestao_projetos,
        name='gestao_projetos',
    ),
    path(
        'gestao/projetos/etiquetas/',
        views.gestao_projetos_etiquetas,
        name='gestao_projetos_etiquetas',
    ),
    path(
        'gestao/solicitacoes-acesso/',
        views.gestao_solicitacoes_acesso,
        name='gestao_solicitacoes_acesso',
    ),
    path(
        'gestao/publicacoes/',
        views.gestao_publicacoes,
        name='gestao_publicacoes',
    ),
    path(
        'gestao/publicacoes/nova/',
        views.gestao_publicacao_nova,
        name='gestao_publicacao_nova',
    ),
    path(
        'gestao/publicacoes/<int:pk>/editar/',
        views.gestao_publicacao_editar,
        name='gestao_publicacao_editar',
    ),
    path(
        'gestao/publicacoes/<int:pk>/excluir/',
        views.gestao_publicacao_excluir,
        name='gestao_publicacao_excluir',
    ),
    path(
        'gestao/projetos/novo/',
        views.gestao_projeto_novo,
        name='gestao_projeto_novo',
    ),
    path(
        'gestao/projetos/<int:pk>/editar/',
        views.gestao_projeto_editar,
        name='gestao_projeto_editar',
    ),
    path(
        'gestao/projetos/<int:pk>/excluir/',
        views.gestao_projeto_excluir,
        name='gestao_projeto_excluir',
    ),
    path(
        'gestao/sair/',
        auth_views.LogoutView.as_view(next_page='gestao_login'),
        name='gestao_logout',
    ),
    path(
        'transparencia/exportar/',
        views.exportar_transparencia,
        name='transparencia_exportar',
    ),
    path(
        'transparencia/documentos/<int:pk>/',
        views.documento_publicacao,
        name='documento_publicacao',
    ),
    path(
        'projetos-acoes/exportar/',
        views.exportar_projetos_acoes,
        name='projetos_acoes_exportar',
    ),
    path(
        'projetos-acoes/<int:pk>/qrcode/',
        views.projeto_qrcode,
        name='projeto_qrcode',
    ),
    path(
        'projetos-acoes/<int:pk>/',
        views.projeto_publico,
        name='projeto_publico',
    ),
    path('transparencia/', views.transparencia, name='transparencia'),
]
