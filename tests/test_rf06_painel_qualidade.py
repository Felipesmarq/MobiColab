"""RF06 — aba "Qualidade dos dados" no novo visual (issue #96).

Os 4 cards e as barras empilhadas já existiam desde o RD05; esta issue soma o
texto "Como ler esta página".
"""

from datetime import UTC, date, datetime
from pathlib import Path

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from streamlit.testing.v1 import AppTest

from dados.mock.config import carregar_config
from dados.mock.gerador import DOMINIO_MOCK, gerar
from dados.pipeline import bronze, ouro, prata
from relatos.models import Lotacao, Relato
from transporte.models import Linha, Sentido

CAMINHO_APP = str(Path(__file__).resolve().parents[1] / "dados" / "dashboard" / "app.py")


@pytest.fixture
def camada_ouro(tmp_path, transactional_db):
    # AppTest roda o script numa thread própria; a transação por savepoint do
    # fixture `db` padrão não é visível para outra thread no SQLite.
    call_command("loaddata", "linhas_dev", verbosity=0)
    (tmp_path / "temperatura").mkdir()
    config = carregar_config()
    config.valores["periodo.dias"] = 1
    config.valores["usuarios.quantidade"] = 20
    gerar(config, fim=date(2026, 10, 1), pasta_temperatura=tmp_path / "temperatura")
    bronze.executar(tmp_path, agora=timezone.now())
    prata.executar()
    ouro.executar()


def test_qualidade_tem_cards_e_como_ler_esta_pagina(camada_ouro):
    at = AppTest.from_file(CAMINHO_APP, default_timeout=60)
    at.run()

    assert not at.exception
    rotulos = [m.label for m in at.metric]
    assert rotulos[16:20] == ["Relatos recebidos", "Removidos", "Substituídos", "Contestações"]

    texto = "\n".join(m.value for m in at.markdown)
    assert "Como ler esta página" in texto
    assert "Confirmação" in texto


def test_qualidade_respeita_filtros_e_origem_e_atualiza_apos_pipeline(tmp_path, transactional_db):
    call_command("loaddata", "linhas_dev", verbosity=0)
    (tmp_path / "temperatura").mkdir()
    usuarios = get_user_model().objects
    real = usuarios.create(email="passageiro@exemplo.com")
    simulado = usuarios.create(email=f"teste@{DOMINIO_MOCK}")

    def criar(linha="061", dia=1, hora=9, usuario=real, removido=False):
        criado_em = datetime(2026, 10, dia, hora, tzinfo=UTC)
        Relato.objects.create(
            linha=Linha.objects.get(codigo=linha),
            usuario=usuario,
            sentido=Sentido.IDA,
            lotacao=Lotacao.LOTADO,
            criado_em=criado_em,
            removido_em=criado_em if removido else None,
        )

    def pipeline():
        bronze.executar(tmp_path, agora=timezone.now())
        prata.executar()
        ouro.executar()

    criar()
    criar(removido=True)
    criar(linha="071")
    criar(linha="SUL")
    criar(hora=23, removido=True)
    criar(dia=2)
    criar(usuario=simulado)
    pipeline()

    at = AppTest.from_file(CAMINHO_APP, default_timeout=60).run()
    at.sidebar.button[0].click().run()
    assert not at.exception
    assert at.sidebar.selectbox[0].value == "real"
    assert at.tabs[4].metric[0].value == "6"

    at.sidebar.multiselect[0].set_value(["onibus"]).run()
    assert at.tabs[4].metric[0].value == "5"
    at.sidebar.multiselect[1].set_value(["061"]).run()
    assert at.tabs[4].metric[0].value == "4"
    at.sidebar.date_input[0].set_value((date(2026, 10, 1), date(2026, 10, 1))).run()
    assert at.tabs[4].metric[0].value == "3"
    at.sidebar.multiselect[2].set_value(["pico_manha"]).run()
    assert at.tabs[4].metric[0].value == "2"
    assert at.tabs[4].metric[1].value == "50%"

    at.sidebar.multiselect[2].set_value(["noite"]).run()
    assert not at.exception
    assert at.tabs[0].metric[0].value == "0"
    assert at.tabs[4].metric[0].value == "1"
    assert at.tabs[4].metric[1].value == "100%"

    at.sidebar.multiselect[2].set_value([]).run()
    at.sidebar.selectbox[0].set_value("mock").run()
    assert at.tabs[4].metric[0].value == "1"
    assert any("DADOS MOCKADOS" in legenda.value for legenda in at.caption)
    criar(usuario=simulado, hora=10)
    pipeline()
    at.sidebar.button[0].click().run()
    assert not at.exception
    assert at.tabs[4].metric[0].value == "2"
