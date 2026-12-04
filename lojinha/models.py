from django.contrib.auth.models import User
from django.db import models
from django.utils.text import slugify


class Categoria(models.Model):
    nome = models.CharField("Nome", max_length=100)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ["nome"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nome)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome


class Vendedor(models.Model):
    usuario = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="loja"
    )
    nome_loja = models.CharField("Nome da loja", max_length=150)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name = "Vendedor"
        verbose_name_plural = "Vendedores"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nome_loja)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome_loja


class Tamanho(models.Model):
    nome = models.CharField("Tamanho", max_length=10, unique=True)
    ordem = models.PositiveSmallIntegerField("Ordem", default=0)

    class Meta:
        verbose_name = "Tamanho"
        verbose_name_plural = "Tamanhos"
        ordering = ["ordem", "nome"]

    def __str__(self):
        return self.nome


class Produto(models.Model):
    vendedor = models.ForeignKey(
        Vendedor, on_delete=models.CASCADE, related_name="produtos"
    )
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        related_name="produtos",
        null=True,
        blank=True,
    )
    nome = models.CharField("Nome", max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    descricao = models.TextField("Descricao", blank=True)
    preco = models.DecimalField("Preco", max_digits=10, decimal_places=2)
    preco_promocional = models.DecimalField(
        "Preco promocional", max_digits=10, decimal_places=2, null=True, blank=True
    )
    imagem = models.ImageField("Imagem", upload_to="produtos/", blank=True)
    tamanhos = models.ManyToManyField(
        Tamanho,
        verbose_name="Tamanhos disponíveis",
        related_name="produtos",
        blank=True,
    )
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"
        ordering = ["nome"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nome)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome
