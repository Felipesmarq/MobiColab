"""RF06 — tema, barra lateral e filtros do painel (issue #91).

Só dá para testar o script do Streamlit sem navegador com `AppTest`; a tela em
si (CSS, cores) foi conferida no navegador na revisão do #97, em 360 px. Aqui
garantimos que o script não quebra e que a barra lateral tem a marca, os filtros
e o aviso de agregados.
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


def test_painel_roda_sem_erro_e_mantem_abas(camada_ouro):
    at = AppTest.from_file(CAMINHO_APP, default_timeout=60)
    at.run()

    assert not at.exception
    assert [t.label for t in at.tabs] == [
        "Visão geral",
        "Lotação",
        "Climatização",
        "Acessibilidade",
        "Qualidade dos dados",
    ]


def test_barra_lateral_tem_marca_filtros_e_aviso_de_agregados(camada_ouro):
    at = AppTest.from_file(CAMINHO_APP, default_timeout=60)
    at.run()

    texto = "\n".join(m.value for m in at.sidebar.markdown)
    assert "MobiColab" in texto
    assert "valem para todas as abas" in texto
    assert "Só números agregados" in texto
    assert [w.label for w in at.sidebar.multiselect] == ["Modal", "Linha", "Faixa horária"]


def test_botao_voltar_para_o_mobicolab_continua_presente(camada_ouro, settings):
    settings.SITE_URL = "https://site.exemplo.org/"
    at = AppTest.from_file(CAMINHO_APP, default_timeout=60)
    at.run()

    texto = "\n".join(m.value for m in at.markdown)
    assert 'href="https://site.exemplo.org/"' in texto
    assert "Voltar para o MobiColab" in texto
