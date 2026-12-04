from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from .models import Categoria, Produto, Vendedor


def index(request):
    categorias = Categoria.objects.all()
    produtos = Produto.objects.filter(ativo=True).select_related("vendedor", "categoria")
    return render(
        request,
        "index.html",
        {"categorias": categorias, "produtos": produtos},
    )


def todos_produtos(request):
    produtos = Produto.objects.filter(ativo=True).select_related("vendedor", "categoria")
    return render(request, "produtos.html", {"produtos": produtos})


def buscar_produtos(request):
    termo = request.GET.get("q", "").strip()
    produtos = (
        Produto.objects.filter(
            Q(nome__icontains=termo)
            | Q(descricao__icontains=termo)
            | Q(vendedor__nome_loja__icontains=termo),
            ativo=True,
        ).select_related("vendedor", "categoria")
        if termo
        else Produto.objects.none()
    )
    return render(
        request,
        "produtos.html",
        {"produtos": produtos, "termo_busca": termo},
    )


def produtos_por_categoria(request, slug):
    categoria = get_object_or_404(Categoria, slug=slug)
    produtos = Produto.objects.filter(
        categoria=categoria, ativo=True
    ).select_related("vendedor")
    return render(
        request,
        "produtos.html",
        {"produtos": produtos, "categoria": categoria},
    )


def detalhe_produto(request, slug):
    produto = get_object_or_404(
        Produto.objects.select_related("vendedor", "categoria"),
        slug=slug,
        ativo=True,
    )
    return render(request, "detalhe_produto.html", {"produto": produto})


def perfil_loja(request, slug):
    vendedor = get_object_or_404(Vendedor, slug=slug)
    produtos = vendedor.produtos.filter(ativo=True)
    return render(
        request,
        "perfil_loja.html",
        {"vendedor": vendedor, "produtos": produtos},
    )


@login_required
def painel_vendedor(request):
    if request.user.is_staff:
        produtos = Produto.objects.select_related("vendedor", "categoria").prefetch_related(
            "tamanhos"
        )
    elif not hasattr(request.user, "loja"):
        produtos = Produto.objects.none()
    else:
        produtos = request.user.loja.produtos.select_related(
            "vendedor", "categoria"
        ).prefetch_related("tamanhos")
    return render(request, "painel_vendedor.html", {"produtos": produtos})


def carrinho(request):
    carrinho = request.session.get("carrinho", {})
    return render(request, "carrinho.html", {"carrinho": carrinho})


INSTITUTIONAL_PAGES = {
    "termos": "Termos e condições",
    "privacidade": "Política de privacidade",
    "suporte": "Suporte e atendimento",
    "trocas_devolucoes": "Trocas e devoluções",
    "pagamentos": "Formas de pagamento",
}


def pagina_institucional(request, pagina):
    titulo = INSTITUTIONAL_PAGES.get(pagina)
    if titulo is None:
        raise Http404("Página institucional não encontrada.")
    return render(
        request,
        f"institucional/{pagina}.html",
        {"titulo_pagina": titulo},
    )
