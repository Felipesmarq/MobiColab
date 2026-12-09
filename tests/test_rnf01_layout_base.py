"""RNF01 e RNF04: layout base mobile-first, acessível, com HTMX e Tailwind."""

import re

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

pytestmark = pytest.mark.django_db


@pytest.fixture
def html(client):
    resposta = client.get(reverse("inicio"))
    assert resposta.status_code == 200
    return resposta.content.decode()


def test_declara_idioma_e_viewport_para_celular(html):
    assert '<html lang="pt-br"' in html
    assert 'name="viewport" content="width=device-width, initial-scale=1"' in html


def test_carrega_css_do_tailwind_e_htmx_locais(html):
    assert "/static/css/tailwind.css" in html
    assert "/static/js/htmx.min.js" in html


def test_assets_estaticos_existem_no_repositorio():
    from django.contrib.staticfiles import finders

    assert finders.find("css/tailwind.css")
    assert finders.find("js/htmx.min.js")


def test_menu_tem_item_painel_com_destino(html, settings):
    """O Painel começou sem destino; com o dashboard (RF06, #63) ele leva a PAINEL_URL."""
    menu = re.search(r"<nav[^>]*aria-label=\"Navegação principal\".*?</nav>", html, re.S)
    assert menu, "menu principal precisa de <nav aria-label='Navegação principal'>"
    assert "Painel" in menu.group(0)
    assert f'href="{settings.PAINEL_URL}"' in menu.group(0)


def test_tem_link_de_pular_para_o_conteudo_e_landmark_main(html):
    assert 'href="#conteudo"' in html
    assert '<main id="conteudo"' in html


def test_csrf_token_enviado_pelo_htmx(html):
    assert "X-CSRFToken" in html


def test_header_mostra_entrar_e_criar_conta_para_visitante(html):
    assert reverse("login") in html
    assert reverse("cadastro") in html
    assert "Sair" not in html


def test_header_mostra_sair_para_usuario_logado(client):
    usuario = get_user_model().objects.create_user(
        email="ana@exemplo.com", password="senha-valida-123"
    )
    client.force_login(usuario)
    resposta = client.get(reverse("inicio"))
    html = resposta.content.decode()
    assert "Sair" in html
    assert reverse("login") not in html


def test_toaster_presente_para_toasts(html):
    assert '<ol id="toaster" class="toaster"' in html
    assert 'aria-live="polite"' in html


def test_mensagens_do_django_viram_toast_no_carregamento(client):
    from transporte.models import Linha, Modal

    linha = Linha.objects.create(
        codigo="060", nome="Cidade Universitária", modal=Modal.ONIBUS, destino_ida="Centro"
    )
    usuario = get_user_model().objects.create_user(
        email="bia@exemplo.com", password="senha-valida-123"
    )
    client.force_login(usuario)
    resposta = client.post(
        reverse("enviar_relato", args=[linha.pk]),
        {"sentido": "ida", "lotacao": "vazio"},
        follow=True,
    )
    html = resposta.content.decode()
    assert 'id="mensagens-django"' in html
    assert "Obrigado por colaborar" in html


def test_carrega_basecoat_e_toast_js(html):
    assert "/static/js/basecoat.min.js" in html
    assert "/static/js/toast.min.js" in html
    assert "/static/js/toasts.js" in html


def test_catalogo_de_componentes_so_existe_em_debug(client, settings):
    """`/_componentes/` é montada na importação de `urls.py` a partir do DEBUG real do
    processo (não é possível religar com `override_settings` sem recarregar o módulo de
    URLs, o que contaminaria os outros testes). Por isso o teste segue o DEBUG do processo."""
    resposta = client.get("/_componentes/")
    if settings.DEBUG:
        assert resposta.status_code == 200
    else:
        assert resposta.status_code == 404
