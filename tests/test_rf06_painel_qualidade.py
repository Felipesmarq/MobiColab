"""RF06 — aba "Qualidade dos dados" no novo visual (issue #96).

Os 4 cards e as barras empilhadas já existiam desde o RD05; esta issue soma o
texto "Como ler esta página".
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


def test_qualidade_tem_cards_e_como_ler_esta_pagina(camada_ouro):
    at = AppTest.from_file(CAMINHO_APP, default_timeout=60)
    at.run()

    assert not at.exception
    rotulos = [m.label for m in at.metric]
    assert rotulos[16:20] == ["Relatos recebidos", "Removidos", "Substituídos", "Contestações"]

    texto = "\n".join(m.value for m in at.markdown)
    assert "Como ler esta página" in texto
    assert "Confirmação" in texto
