"""RF06 — aba "Lotação" no novo visual (issue #93).

Cards de indicador e mapa de calor linha × hora. O estado "sem dados" (quando
o mínimo de relatos por célula não é atingido) é de `calculos.py` e já tem
cobertura determinística em `test_rd05_dashboard.py`; aqui só garantimos que a
tela renderiza sem erro com os cards certos.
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


def test_lotacao_tem_4_cards_e_mapa_de_calor(camada_ouro):
    at = AppTest.from_file(CAMINHO_APP, default_timeout=60)
    at.run()

    assert not at.exception
    rotulos = [m.label for m in at.metric]
    assert rotulos[4:8] == [
        "Relatos 'Lotado'",
        "Linha mais lotada",
        "Horário mais cheio",
        "Faixa mais tranquila",
    ]
    legendas = "\n".join(c.value for c in at.caption)
    assert "ficam em branco" in legendas
