"""RF06 — aba "Visão geral" no novo visual (issue #92).

RD07 pede 4 indicadores em cards, o gráfico de volume (relatos por dia) e uma
legenda de leitura abaixo dele. O resto da aba já veio das issues #90/#91.
"""

from datetime import date
from pathlib import Path

import pytest
from django.core.management import call_command
from django.utils import timezone
from streamlit.testing.v1 import AppTest

from dados.mock.config import carregar_config
from dados.mock.gerador import gerar
from dados.pipeline import bronze, ouro, prata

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


def test_visao_geral_tem_4_cards_grafico_de_volume_e_legenda(camada_ouro):
    at = AppTest.from_file(CAMINHO_APP, default_timeout=60)
    at.run()

    assert not at.exception
    rotulos = [m.label for m in at.metric]
    assert rotulos[:4] == [
        "Relatos válidos",
        "Linhas com relato",
        "Relatos de 'lotado'",
        "Dias no período",
    ]

    legendas = "\n".join(c.value for c in at.caption)
    assert "ritmo da semana" in legendas
