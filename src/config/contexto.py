from django.conf import settings


def painel(request):
    """Endereço do dashboard para o item "Painel" do menu (RF06)."""
    return {"PAINEL_URL": settings.PAINEL_URL}
