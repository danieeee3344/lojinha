from django.conf import settings

from .models import Categoria


def storefront(request):
    cart = request.session.get("carrinho", {})
    operator_name = settings.MARKETPLACE_OPERATOR_NAME
    operator_document = settings.MARKETPLACE_OPERATOR_DOCUMENT
    operator_address = settings.MARKETPLACE_OPERATOR_ADDRESS
    return {
        "categorias_menu": Categoria.objects.all(),
        "carrinho_total": len(cart) if isinstance(cart, dict) else 0,
        "marketplace_info": {
            "operator_name": operator_name or None,
            "operator_document": operator_document or None,
            "operator_address": operator_address or None,
            "support_email": settings.MARKETPLACE_SUPPORT_EMAIL,
            "checkout_enabled": settings.MARKETPLACE_CHECKOUT_ENABLED,
            "legal_identity_pending": not all(
                (operator_name, operator_document, operator_address)
            ),
        },
    }
