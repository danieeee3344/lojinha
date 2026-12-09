import io
import os
import shutil
import tempfile

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Categoria, Produto, Tamanho, Vendedor


class PasswordHashingTests(TestCase):
    def test_password_is_stored_as_argon2_hash(self):
        password = "Senha-forte-para-teste-2026!"
        user = User.objects.create_user(username="teste", password=password)

        user.refresh_from_db()

        self.assertTrue(user.password.startswith("argon2$"))
        self.assertNotEqual(user.password, password)
        self.assertTrue(user.check_password(password))
        self.assertFalse(user.check_password("senha-incorreta"))


class StorefrontRenderingTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username="vendedora", password="senha-teste")
        self.categoria = Categoria.objects.create(nome="Feminino")
        self.vendedor = Vendedor.objects.create(usuario=user, nome_loja="Atelier")
        self.produto = Produto.objects.create(
            vendedor=self.vendedor,
            categoria=self.categoria,
            nome="Camisa de linho",
            preco="129.90",
        )
        self.produto.tamanhos.add(Tamanho.objects.get(nome="M"))

    def test_storefront_pages_render(self):
        paths = (
            reverse("index"),
            reverse("todos_produtos"),
            reverse("buscar_produtos") + "?q=linho",
            reverse("produtos_por_categoria", args=[self.categoria.slug]),
            reverse("detalhe_produto", args=[self.produto.slug]),
            reverse("perfil_loja", args=[self.vendedor.slug]),
            reverse("login"),
            reverse("carrinho"),
            reverse("termos"),
            reverse("privacidade"),
            reverse("suporte"),
            reverse("trocas_devolucoes"),
            reverse("pagamentos"),
        )

        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_institutional_pages_explain_current_marketplace_status(self):
        page_expectations = (
            ("termos", "Termos e condições", "não aceita pedidos nem pagamentos"),
            ("privacidade", "Política de privacidade", "controlador ainda pendente"),
            ("suporte", "Suporte e atendimento", "danielregis900@gmail.com"),
            ("trocas_devolucoes", "Trocas e devoluções", "7 dias"),
            ("pagamentos", "Formas de pagamento", "Nenhuma forma de pagamento"),
        )

        for route_name, heading, content in page_expectations:
            with self.subTest(page=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, heading)
                self.assertContains(response, content)

    def test_footer_links_all_institutional_pages_and_discloses_no_checkout(self):
        response = self.client.get(reverse("index"))

        for route_name in (
            "termos",
            "privacidade",
            "suporte",
            "trocas_devolucoes",
            "pagamentos",
        ):
            self.assertContains(response, reverse(route_name))
        self.assertContains(response, "não aceita pedidos ou pagamentos")
        self.assertNotContains(response, "Frete grátis")

    def test_vendor_panel_redirects_to_login_when_signed_out(self):
        response = self.client.get(reverse("painel_vendedor"), follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "login.html")

    def test_product_detail_displays_available_sizes(self):
        response = self.client.get(
            reverse("detalhe_produto", args=[self.produto.slug])
        )

        self.assertContains(response, "Tamanhos disponíveis")
        self.assertContains(response, "M")

    def test_admin_can_open_product_form_with_image_price_and_size_fields(self):
        admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="Senha-forte-para-teste-2026!",
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("admin:lojinha_produto_add"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Preço")
        self.assertContains(response, "Imagem")
        self.assertContains(response, "Tamanhos disponíveis")
        self.assertContains(response, ">M<")

    def test_admin_can_create_product_with_selected_sizes(self):
        admin_user = User.objects.create_superuser(
            username="admin-create",
            email="admin-create@example.com",
            password="Senha-forte-para-teste-2026!",
        )
        self.client.force_login(admin_user)

        response = self.client.post(
            reverse("admin:lojinha_produto_add"),
            {
                "nome": "Calça de alfaiataria",
                "slug": "",
                "descricao": "Calça de teste",
                "vendedor": self.vendedor.pk,
                "categoria": self.categoria.pk,
                "preco": "199.90",
                "preco_promocional": "",
                "tamanhos": [
                    Tamanho.objects.get(nome="P").pk,
                    Tamanho.objects.get(nome="M").pk,
                ],
                "ativo": "on",
                "_save": "Salvar",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        produto = Produto.objects.get(nome="Calça de alfaiataria")
        self.assertEqual(str(produto.preco), "199.90")
        self.assertEqual(
            list(produto.tamanhos.values_list("nome", flat=True)),
            ["P", "M"],
        )

    def test_non_staff_user_cannot_open_admin_product_form(self):
        user = User.objects.create_user(username="cliente", password="senha-teste")
        self.client.force_login(user)

        response = self.client.get(reverse("admin:lojinha_produto_add"))

        self.assertEqual(response.status_code, 302)

    def test_admin_user_sees_admin_shortcut(self):
        admin_user = User.objects.create_superuser(
            username="admin-nav",
            email="admin-nav@example.com",
            password="Senha-forte-para-teste-2026!",
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("index"))

        self.assertContains(response, "Administração")
        self.assertContains(response, reverse("admin:index"))


class PopularLojaCommandTests(TestCase):
    def setUp(self):
        self.media_root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media_root, ignore_errors=True)
        override = override_settings(MEDIA_ROOT=self.media_root)
        override.enable()
        self.addCleanup(override.disable)

    def test_cadastra_pecas_com_imagens(self):
        call_command("popular_loja", stdout=io.StringIO())

        produtos = Produto.objects.all()
        self.assertEqual(produtos.count(), 8)
        for produto in produtos:
            with self.subTest(produto=produto.slug):
                self.assertTrue(produto.imagem)
                self.assertTrue(os.path.exists(produto.imagem.path))
                self.assertTrue(produto.tamanhos.exists())

        response = self.client.get(reverse("index"))
        self.assertContains(response, produtos.first().imagem.url)

    def test_pode_rodar_mais_de_uma_vez(self):
        call_command("popular_loja", stdout=io.StringIO())
        imagem = Produto.objects.get(slug="calca-jeans-reta").imagem.name

        call_command("popular_loja", stdout=io.StringIO())

        self.assertEqual(Produto.objects.count(), 8)
        self.assertEqual(Vendedor.objects.filter(nome_loja="Lojinha Demo").count(), 1)
        self.assertEqual(
            Produto.objects.get(slug="calca-jeans-reta").imagem.name, imagem
        )
