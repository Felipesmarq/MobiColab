"""RF06 — "Painel" no menu leva ao dashboard; demo sobe com um comando (issue #63)."""

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.urls import reverse

from dados.mock.gerador import DOMINIO_MOCK
from dados.pipeline import banco
from dados.pipeline.esquemas import OURO_RELATOS_POR_HORA
from relatos.models import Relato
from transporte.models import Linha

pytestmark = pytest.mark.django_db


def test_menu_leva_ao_painel_para_qualquer_visitante(client, settings):
    settings.PAINEL_URL = "https://painel.exemplo.org/"
    pagina = client.get(reverse("inicio")).content.decode()
    assert 'href="https://painel.exemplo.org/"' in pagina
    assert 'aria-disabled="true"' not in pagina


@pytest.fixture
def externos(tmp_path, monkeypatch):
    (tmp_path / "temperatura").mkdir()
    monkeypatch.setattr("dados.mock.gerador.PASTA_TEMPERATURA", tmp_path / "temperatura")
    monkeypatch.setattr("dados.pipeline.bronze.PASTA_EXTERNOS", tmp_path)
    return tmp_path


def test_preparar_demo_carrega_linhas_gera_mock_e_roda_o_pipeline(externos, capsys):
    call_command("preparar_demo", "--dias", "1")

    assert Linha.objects.exists()
    assert Relato.objects.exists()
    assert banco.existe(OURO_RELATOS_POR_HORA)
    assert "Demonstração pronta" in capsys.readouterr().out


def test_preparar_demo_de_novo_nao_refaz_os_dados(externos):
    call_command("preparar_demo", "--dias", "1")
    primeiro = Relato.objects.order_by("pk").first().pk

    call_command("preparar_demo", "--dias", "1")
    assert Relato.objects.order_by("pk").first().pk == primeiro  # mock mantido

    call_command("preparar_demo", "--dias", "1", "--forcar")
    assert Relato.objects.order_by("pk").first().pk != primeiro  # mock refeito
    assert get_user_model().objects.filter(email__endswith="@" + DOMINIO_MOCK).exists()
