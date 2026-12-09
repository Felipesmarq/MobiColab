import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_cadastro_cria_conta_por_email_e_autentica(client):
    resposta = client.post(
        reverse("cadastro"),
        {
            "email": "passageira@EXEMPLO.com",
            "password1": "senha-forte-12345",
            "password2": "senha-forte-12345",
        },
    )

    usuario = get_user_model().objects.get(email="passageira@exemplo.com")
    assert resposta.status_code == 302
    assert resposta.headers["Location"] == reverse("inicio")
    assert client.get(reverse("inicio")).wsgi_request.user == usuario


def test_cadastro_recusa_senhas_diferentes(client):
    resposta = client.post(
        reverse("cadastro"),
        {
            "email": "passageira@exemplo.com",
            "password1": "senha-forte-12345",
            "password2": "outra-senha",
        },
    )

    assert resposta.status_code == 200
    assert not get_user_model().objects.exists()


def test_login_usa_email_e_senha_da_conta(client):
    usuario = get_user_model().objects.create_user(
        email="passageira@exemplo.com", password="senha-forte-12345"
    )

    resposta = client.post(
        reverse("login"),
        {"username": usuario.email, "password": "senha-forte-12345"},
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == reverse("inicio")


def test_cadastro_recusa_email_repetido_com_outra_caixa(client):
    get_user_model().objects.create_user(email="passageira@exemplo.com", password="x")

    resposta = client.post(
        reverse("cadastro"),
        {
            "email": "Passageira@exemplo.com",
            "password1": "senha-forte-12345",
            "password2": "senha-forte-12345",
        },
    )

    assert resposta.status_code == 200
    assert "Já existe uma conta com este e-mail" in resposta.content.decode()
    assert get_user_model().objects.count() == 1


def test_logout_encerra_a_sessao(client):
    usuario = get_user_model().objects.create_user(
        email="passageira@exemplo.com", password="senha-forte-12345"
    )
    client.force_login(usuario)

    resposta = client.post(reverse("logout"))

    assert resposta.status_code == 302
    assert not client.get(reverse("inicio")).wsgi_request.user.is_authenticated


def test_status_da_linha_nao_exige_login(client):
    from transporte.models import Linha, Modal

    linha = Linha.objects.create(
        codigo="060", nome="Cidade Universitária", modal=Modal.ONIBUS, destino_ida="CDU"
    )

    assert client.get(reverse("linha_status", args=[linha.pk])).status_code == 200


def test_pagina_cadastro_tem_formulario_htmx(client):
    pagina = client.get(reverse("cadastro")).content.decode()

    assert 'id="formulario-cadastro"' in pagina
    assert "hx-post=" in pagina
    assert '"timeout"' in pagina
    assert 'id="erro-rede"' in pagina
    assert "js/cadastro.js" in pagina
    assert reverse("login") in pagina


def test_cadastro_com_erros_mostra_resumo_e_aria_invalid(client):
    # E-mail repetido + senha curta: dois campos com erro ao mesmo tempo
    # (password1 isolado não é validado pelo UserCreationForm, só password2).
    get_user_model().objects.create_user(email="passageira@exemplo.com", password="x")

    resposta = client.post(
        reverse("cadastro"),
        {"email": "passageira@exemplo.com", "password1": "1234567", "password2": "1234567"},
    )
    pagina = resposta.content.decode()

    assert resposta.status_code == 200
    assert "Corrija 2 campos para continuar" in pagina
    assert 'href="#id_email"' in pagina
    assert 'href="#id_password2"' in pagina
    assert 'aria-invalid="true"' in pagina
    assert get_user_model().objects.count() == 1


def test_cadastro_bem_sucedido_mostra_toast_conta_criada(client):
    resposta = client.post(
        reverse("cadastro"),
        {
            "email": "passageira@exemplo.com",
            "password1": "senha-forte-12345",
            "password2": "senha-forte-12345",
        },
        follow=True,
    )
    pagina = resposta.content.decode()

    assert resposta.status_code == 200
    assert 'id="mensagens-django"' in pagina
    assert "Conta criada" in pagina
