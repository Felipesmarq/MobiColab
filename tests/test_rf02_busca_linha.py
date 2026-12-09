import pytest
from django.urls import reverse

from transporte.models import Linha, Modal

pytestmark = pytest.mark.django_db


@pytest.fixture
def linhas():
    return [
        Linha.objects.create(
            codigo=codigo,
            nome=nome,
            modal=Modal.ONIBUS,
            destino_ida=nome,
            destino_volta="Centro",
        )
        for codigo, nome in [
            ("060", "Cidade Universitária"),
            ("061", "Piedade"),
            ("062", "Centro"),
        ]
    ]


def test_busca_por_codigo_ou_nome_e_mostra_destinos(client, linhas):
    resposta = client.get(reverse("inicio"), {"q": "060"})

    assert resposta.status_code == 200
    assert b"060" in resposta.content
    assert b"Cidade Universit" in resposta.content
    assert b"061" not in resposta.content

    resposta = client.get(reverse("inicio"), {"q": "Piedade"})
    assert b"061" in resposta.content
    assert b"Centro" in resposta.content


def test_busca_sem_resultados_exibe_sugestao(client):
    resposta = client.get(reverse("inicio"), {"q": "inexistente"})
    pagina = resposta.content.decode()

    assert resposta.status_code == 200
    assert "Nenhuma linha encontrada" in pagina
    assert "Confira o número na placa do ponto" in pagina
    assert "Limpar busca" in pagina


def test_linhas_mais_recentes_aparecem_primeiro(client, linhas):
    client.get(reverse("linha_status", args=[linhas[1].pk]))

    resposta = client.get(reverse("inicio"))

    conteudo = resposta.content.decode()
    assert "Suas linhas recentes" in conteudo
    assert conteudo.index("Piedade") < conteudo.index("Cidade Universit")


def test_pagina_inicio_tem_busca_htmx_com_esqueleto_e_aria_live(client):
    pagina = client.get(reverse("inicio")).content.decode()

    assert 'hx-trigger="input changed delay:300ms, search"' in pagina
    assert 'hx-indicator="#esqueleto-busca"' in pagina
    assert 'id="esqueleto-busca"' in pagina
    assert 'id="resultados-busca"' in pagina
    assert 'aria-live="polite"' in pagina


def test_contagem_de_resultados_e_anunciada(client, linhas):
    pagina = client.get(reverse("inicio"), {"q": "060"}).content.decode()

    assert "1 linha" in pagina


def test_api_de_busca_retorna_modal_e_destinos(client, linhas):
    resposta = client.get(reverse("api_linhas"), {"q": "060"})

    assert resposta.status_code == 200
    assert resposta.json() == [
        {
            "id": linhas[0].pk,
            "codigo": "060",
            "nome": "Cidade Universitária",
            "modal": "onibus",
            "operadora": "",
            "destino_ida": "Cidade Universitária",
            "destino_volta": "Centro",
        }
    ]
