from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("produtos/", views.todos_produtos, name="todos_produtos"),
    path("buscar/", views.buscar_produtos, name="buscar_produtos"),
    path(
        "categoria/<slug:slug>/",
        views.produtos_por_categoria,
        name="produtos_por_categoria",
    ),
    path("produto/<slug:slug>/", views.detalhe_produto, name="detalhe_produto"),
    path("loja/<slug:slug>/", views.perfil_loja, name="perfil_loja"),
    path("painel/", views.painel_vendedor, name="painel_vendedor"),
    path("carrinho/", views.carrinho, name="carrinho"),
    path(
        "institucional/termos/",
        views.pagina_institucional,
        {"pagina": "termos"},
        name="termos",
    ),
    path(
        "institucional/privacidade/",
        views.pagina_institucional,
        {"pagina": "privacidade"},
        name="privacidade",
    ),
    path(
        "institucional/suporte/",
        views.pagina_institucional,
        {"pagina": "suporte"},
        name="suporte",
    ),
    path(
        "institucional/trocas-e-devolucoes/",
        views.pagina_institucional,
        {"pagina": "trocas_devolucoes"},
        name="trocas_devolucoes",
    ),
    path(
        "institucional/pagamentos/",
        views.pagina_institucional,
        {"pagina": "pagamentos"},
        name="pagamentos",
    ),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
