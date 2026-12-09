"""RF01 — tela Entrar no novo visual (issue #85): card com e-mail/senha, erro
genérico de credenciais, aviso de rede e volta ao formulário de origem depois
do login (RNF03, RNF04)."""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

pytestmark = pytest.mark.django_db

HTMX = {"HTTP_HX_REQUEST": "true"}


@pytest.fixture
def usuaria():
    return get_user_model().objects.create_user(
        email="passageira@exemplo.com", password="senha-forte-12345"
    )


def test_pagina_entrar_tem_formulario_htmx_e_alternar_senha(client):
    pagina = client.get(reverse("login")).content.decode()

    assert 'id="formulario-entrar"' in pagina
    assert "hx-post=" in pagina
    assert '"timeout"' in pagina
    assert 'id="erro-rede"' in pagina
    assert "data-alternar-senha" in pagina
    assert "js/entrar.js" in pagina
    assert reverse("cadastro") in pagina


def test_credenciais_invalidas_mostra_alerta_generico_e_mantem_email(client):
    resposta = client.post(
        reverse("login"), {"username": "passageira@exemplo.com", "password": "errada"}
    )
    pagina = resposta.content.decode()

    assert resposta.status_code == 200
    assert "E-mail ou senha inválidos." in pagina
    assert 'role="alert"' in pagina
    assert 'value="passageira@exemplo.com"' in pagina


def test_login_por_htmx_com_credenciais_invalidas_devolve_o_formulario(client):
    resposta = client.post(
        reverse("login"),
        {"username": "passageira@exemplo.com", "password": "errada"},
        **HTMX,
    )
    pagina = resposta.content.decode()

    assert resposta.status_code == 200
    assert "HX-Redirect" not in resposta.headers
    assert 'id="formulario-entrar"' in pagina


def test_login_correto_redireciona_ao_destino_original(client, usuaria):
    destino = reverse("enviar_relato", args=[1])
    resposta = client.get(reverse("enviar_relato", args=[1]), follow=False)
    # Visitante sem conta é mandado para o login com "next" apontando de volta.
    assert resposta.status_code == 302
    assert f"next={destino}" in resposta.headers["Location"].replace("%2F", "/")

    resposta = client.post(
        reverse("login") + f"?next={destino}",
        {"username": usuaria.email, "password": "senha-forte-12345", "next": destino},
    )
    assert resposta.status_code == 302
    assert resposta.headers["Location"] == destino
