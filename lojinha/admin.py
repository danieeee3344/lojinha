from django.contrib import admin
from django.utils.html import format_html

from .models import Categoria, Produto, Tamanho, Vendedor


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nome", "slug")
    prepopulated_fields = {"slug": ("nome",)}


@admin.register(Vendedor)
class VendedorAdmin(admin.ModelAdmin):
    list_display = ("nome_loja", "usuario", "slug")
    prepopulated_fields = {"slug": ("nome_loja",)}


@admin.register(Tamanho)
class TamanhoAdmin(admin.ModelAdmin):
    list_display = ("nome", "ordem")
    ordering = ("ordem", "nome")
    search_fields = ("nome",)


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "Informações da peça",
            {"fields": ("nome", "slug", "descricao", "vendedor", "categoria")},
        ),
        (
            "Preço e disponibilidade",
            {"fields": ("preco", "preco_promocional", "tamanhos", "ativo")},
        ),
        ("Imagem", {"fields": ("imagem", "visualizar_imagem")}),
    )
    list_display = (
        "nome",
        "vendedor",
        "categoria",
        "preco",
        "exibir_tamanhos",
        "ativo",
    )
    list_filter = ("ativo", "categoria")
    search_fields = ("nome", "descricao", "tamanhos__nome")
    prepopulated_fields = {"slug": ("nome",)}
    filter_horizontal = ("tamanhos",)
    readonly_fields = ("visualizar_imagem",)
    list_select_related = ("vendedor", "categoria")

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("tamanhos")

    @admin.display(description="Tamanhos")
    def exibir_tamanhos(self, obj):
        return ", ".join(tamanho.nome for tamanho in obj.tamanhos.all()) or "—"

    @admin.display(description="Pré-visualização")
    def visualizar_imagem(self, obj):
        if not obj or not obj.imagem:
            return "Nenhuma imagem enviada."
        return format_html(
            '<img src="{}" alt="{}" style="max-height: 220px; max-width: 220px;">',
            obj.imagem.url,
            obj.nome,
        )
