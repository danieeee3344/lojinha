"""Cadastra categorias, uma loja de demonstração e peças com imagens.

As imagens ficam versionadas em ``lojinha/seed/imagens/`` e são copiadas para
``MEDIA_ROOT`` ao rodar o comando (créditos em ``seed/CREDITOS.md``), de modo
que qualquer pessoa que clonar o projeto veja a vitrine completa:

    python manage.py popular_loja

O comando pode ser executado mais de uma vez sem duplicar dados. Use
``--recriar-imagens`` para substituir as imagens das peças já cadastradas.
"""

from decimal import Decimal
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from lojinha.models import Categoria, Produto, Tamanho, Vendedor

PASTA_IMAGENS = Path(__file__).resolve().parents[2] / "seed" / "imagens"

CATEGORIAS = ("Camisetas", "Camisas", "Vestidos", "Calças", "Saias", "Casacos", "Shorts")

PRODUTOS = (
    {
        "slug": "camiseta-basica-branca",
        "nome": "Camiseta básica branca",
        "categoria": "Camisetas",
        "preco": "59.90",
        "preco_promocional": None,
        "tamanhos": ("P", "M", "G", "GG"),
        "descricao": "Camiseta de algodão com modelagem reta e gola careca.",
    },
    {
        "slug": "camisa-xadrez-verde",
        "nome": "Camisa xadrez verde",
        "categoria": "Camisas",
        "preco": "149.90",
        "preco_promocional": "119.90",
        "tamanhos": ("P", "M", "G"),
        "descricao": "Camisa xadrez de algodão com botões e manga longa.",
    },
    {
        "slug": "vestido-laranja-manga-bufante",
        "nome": "Vestido laranja de manga bufante",
        "categoria": "Vestidos",
        "preco": "189.90",
        "preco_promocional": None,
        "tamanhos": ("PP", "P", "M", "G"),
        "descricao": "Vestido midi com mangas bufantes, cintura marcada e saia fluida.",
    },
    {
        "slug": "calca-jeans-reta",
        "nome": "Calça jeans reta",
        "categoria": "Calças",
        "preco": "169.90",
        "preco_promocional": "139.90",
        "tamanhos": ("P", "M", "G", "GG", "XG"),
        "descricao": "Calça jeans de perna reta e cinco bolsos, lavagem escura.",
    },
    {
        "slug": "saia-de-tule-caramelo",
        "nome": "Saia de tule caramelo",
        "categoria": "Saias",
        "preco": "129.90",
        "preco_promocional": None,
        "tamanhos": ("P", "M", "G"),
        "descricao": "Saia midi de tule com cós de elástico e caimento leve.",
    },
    {
        "slug": "moletom-com-capuz-bege",
        "nome": "Moletom com capuz bege",
        "categoria": "Casacos",
        "preco": "199.90",
        "preco_promocional": None,
        "tamanhos": ("P", "M", "G", "GG", "XG", "XXG"),
        "descricao": "Moletom felpado com capuz, cordão e bolso canguru.",
    },
    {
        "slug": "jaqueta-bomber-ferrugem",
        "nome": "Jaqueta bomber ferrugem",
        "categoria": "Casacos",
        "preco": "249.90",
        "preco_promocional": "209.90",
        "tamanhos": ("M", "G", "GG"),
        "descricao": "Jaqueta bomber leve com zíper frontal e punhos canelados.",
    },
    {
        "slug": "short-jeans-azul",
        "nome": "Short jeans azul",
        "categoria": "Shorts",
        "preco": "99.90",
        "preco_promocional": None,
        "tamanhos": ("PP", "P", "M", "G"),
        "descricao": "Short jeans de cintura alta com barra dobrada, lavagem média.",
    },
)


class Command(BaseCommand):
    help = "Cadastra categorias, uma loja de demonstração e peças com imagens."

    def add_arguments(self, parser):
        parser.add_argument(
            "--recriar-imagens",
            action="store_true",
            help="Substitui as imagens das peças que já têm imagem.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        recriar = options["recriar_imagens"]

        categorias = {}
        for nome in CATEGORIAS:
            categorias[nome], _ = Categoria.objects.get_or_create(nome=nome)

        usuario, criado = User.objects.get_or_create(username="lojinha-demo")
        if criado:
            usuario.set_unusable_password()
            usuario.save()
        vendedor, _ = Vendedor.objects.get_or_create(
            usuario=usuario, defaults={"nome_loja": "Lojinha Demo"}
        )

        tamanhos = {t.nome: t for t in Tamanho.objects.all()}
        criados = atualizados = 0

        for dados in PRODUTOS:
            preco_promocional = dados["preco_promocional"]
            produto, novo = Produto.objects.update_or_create(
                slug=dados["slug"],
                defaults={
                    "vendedor": vendedor,
                    "categoria": categorias[dados["categoria"]],
                    "nome": dados["nome"],
                    "descricao": dados["descricao"],
                    "preco": Decimal(dados["preco"]),
                    "preco_promocional": (
                        Decimal(preco_promocional) if preco_promocional else None
                    ),
                    "ativo": True,
                },
            )
            produto.tamanhos.set(
                [tamanhos[nome] for nome in dados["tamanhos"] if nome in tamanhos]
            )

            if recriar or not produto.imagem:
                caminho = PASTA_IMAGENS / f"{dados['slug']}.jpg"
                if produto.imagem:
                    produto.imagem.delete(save=False)
                with caminho.open("rb") as arquivo:
                    produto.imagem.save(caminho.name, File(arquivo), save=True)

            if novo:
                criados += 1
            else:
                atualizados += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Loja populada: {criados} peças criadas, {atualizados} atualizadas."
            )
        )
