"""RD05 — cálculos do dashboard (issue #60).

O painel só lê a camada ouro e toda taxa sai de contagens somadas, nunca de
média de taxas (README da trilha de dados).
"""

from datetime import date

import pandas as pd
import pytest
from django.core.management import call_command
from django.utils import timezone

from dados.dashboard import calculos
from dados.dashboard.dados import carregar
from dados.mock.config import carregar_config
from dados.mock.gerador import gerar
from dados.pipeline import bronze, ouro, prata
from dados.pipeline.esquemas import CRUZAMENTOS


def _celula(**campos):
    padrao = {
        "data": date(2026, 10, 1),
        "hora": 7,
        "faixa_horaria": "pico_manha",
        "linha_codigo": "060",
        "modal": "onibus",
        "sentido": "ida",
        "origem": "mock",
        "temperatura_c": 28.0,
        "n_relatos": 10,
        "n_lotado": 5,
        "n_ar_funcionando": 0,
        "n_ar_nao_funcionando": 0,
        "n_quente": 0,
        "n_frio": 0,
        "n_agradavel": 0,
        "n_vaga_disponivel": 0,
        "n_vaga_ocupada": 0,
        **{coluna: 0 for coluna in CRUZAMENTOS},
    }
    return {**padrao, **campos}


@pytest.fixture
def por_hora():
    return pd.DataFrame(
        [
            _celula(n_relatos=10, n_lotado=9),
            _celula(n_relatos=90, n_lotado=9, hora=12, faixa_horaria="entre_picos"),
            _celula(linha_codigo="SUL", modal="metro", n_relatos=4, n_lotado=4),
            _celula(data=date(2026, 10, 2), n_relatos=2, n_lotado=0),
        ]
    )


def test_filtros_combinam_modal_linha_periodo_e_faixa(por_hora):
    assert len(calculos.filtrar(por_hora, modais=["metro"])) == 1
    assert len(calculos.filtrar(por_hora, linhas=["060"])) == 3
    assert len(calculos.filtrar(por_hora, periodo=(date(2026, 10, 2), date(2026, 10, 2)))) == 1
    assert len(calculos.filtrar(por_hora, faixas=["entre_picos"], linhas=["060"])) == 1
    assert len(calculos.filtrar(por_hora)) == 4  # sem filtro, tudo


def test_taxa_vem_da_soma_das_contagens_e_nao_da_media(por_hora):
    linha = calculos.lotacao_linha_hora(calculos.filtrar(por_hora, linhas=["060"]))
    sete = linha[linha["hora"] == 7].iloc[0]
    assert sete["n_relatos"] == 12
    assert sete["taxa_lotado"] == pytest.approx(9 / 12)  # média das taxas daria (0,9 + 0) / 2


def test_lotacao_linha_hora_deixa_celula_com_poucos_relatos_em_branco():
    df = pd.DataFrame(
        [
            _celula(linha_codigo="A", hora=7, n_relatos=10, n_lotado=5),
            _celula(linha_codigo="B", hora=7, n_relatos=3, n_lotado=3),  # abaixo do mínimo
        ]
    )
    mapa = calculos.lotacao_linha_hora(df, minimo=5)
    assert mapa["linha_codigo"].tolist() == ["A"]


def test_linha_mais_lotada_e_horario_mais_cheio():
    df = pd.DataFrame(
        [
            _celula(linha_codigo="A", hora=7, n_relatos=10, n_lotado=9),
            _celula(linha_codigo="B", hora=7, n_relatos=10, n_lotado=2),
            _celula(linha_codigo="A", hora=20, n_relatos=10, n_lotado=1),
        ]
    )
    mapa = calculos.lotacao_linha_hora(df)
    linha, taxa_linha = calculos.linha_mais_lotada(mapa)
    assert linha == "A"
    assert taxa_linha == pytest.approx(10 / 20)  # soma das duas horas da linha A

    hora, taxa_hora = calculos.horario_mais_cheio(mapa)
    assert hora == 7
    assert taxa_hora == pytest.approx(11 / 20)


def test_linha_mais_lotada_e_horario_mais_cheio_sem_dados():
    vazio = calculos.lotacao_linha_hora(pd.DataFrame(columns=list(_celula().keys())))
    assert calculos.linha_mais_lotada(vazio) is None
    assert calculos.horario_mais_cheio(vazio) is None


def test_faixa_mais_tranquila_ignora_faixa_com_poucos_relatos():
    df = pd.DataFrame(
        [
            _celula(faixa_horaria="pico_manha", n_relatos=10, n_lotado=8),
            _celula(faixa_horaria="madrugada", n_relatos=2, n_lotado=0),  # abaixo do mínimo
            _celula(faixa_horaria="noite", n_relatos=10, n_lotado=1),
        ]
    )
    faixa, taxa = calculos.faixa_mais_tranquila(df)
    assert faixa == "noite"
    assert taxa == pytest.approx(0.1)


def test_indicadores(por_hora):
    resumo = calculos.indicadores(por_hora)
    assert resumo["relatos"] == 106
    assert resumo["linhas"] == 2
    assert resumo["taxa_lotado"] == pytest.approx(22 / 106)
    assert resumo["so_mock"]


def test_falha_do_ar_exige_minimo_e_traz_intervalo():
    df = pd.DataFrame(
        [
            _celula(linha_codigo="A", n_ar_nao_funcionando=20, n_ar_funcionando=20),
            _celula(linha_codigo="B", n_ar_nao_funcionando=2, n_ar_funcionando=3),
        ]
    )
    ranking = calculos.falha_do_ar(df, minimo=30)
    assert ranking["linha_codigo"].tolist() == ["A"]  # B tem só 5 informados
    a = ranking.iloc[0]
    assert a["taxa"] == pytest.approx(0.5)
    assert a["ic_baixo"] < 0.5 < a["ic_alto"]


def test_quente_por_hora_cruza_com_a_temperatura():
    df = pd.DataFrame(
        [
            _celula(hora=10, temperatura_c=25.0, n_quente=2, n_agradavel=8),
            _celula(hora=11, temperatura_c=30.0, n_quente=8, n_agradavel=2),
            _celula(hora=12, temperatura_c=31.0, n_quente=1, n_agradavel=0),  # poucos relatos
        ]
    )
    pontos = calculos.quente_por_hora(df, minimo=5)
    assert pontos["temperatura_c"].tolist() == [25.0, 30.0]
    assert pontos["taxa_quente"].tolist() == [0.2, 0.8]


def test_taxa_informada_e_ocupada_pico_e_fora():
    df = pd.DataFrame(
        [
            _celula(
                faixa_horaria="pico_manha", n_relatos=10, n_vaga_ocupada=6, n_vaga_disponivel=4
            ),
            _celula(faixa_horaria="madrugada", n_relatos=10, n_vaga_ocupada=1, n_vaga_disponivel=9),
        ]
    )
    assert calculos.taxa_informada_vaga(df) == pytest.approx(1.0)
    pico, fora = calculos.taxa_ocupada_pico_e_fora(df)
    assert pico == pytest.approx(0.6)
    assert fora == pytest.approx(0.1)


def test_modal_mais_critico():
    df = pd.DataFrame(
        [
            _celula(modal="onibus", n_vaga_ocupada=2, n_vaga_disponivel=8),
            _celula(modal="metro", n_vaga_ocupada=9, n_vaga_disponivel=1),
        ]
    )
    modal, taxa = calculos.modal_mais_critico(df)
    assert modal == "metro"
    assert taxa == pytest.approx(0.9)

    vazio = pd.DataFrame(columns=list(_celula().keys()))
    assert calculos.modal_mais_critico(vazio) is None


def test_vaga_por_faixa_traz_a_lotacao_junto():
    df = pd.DataFrame(
        [
            _celula(n_vaga_ocupada=3, n_vaga_disponivel=1, n_relatos=10, n_lotado=6),
            _celula(faixa_horaria="madrugada", hora=2, n_vaga_ocupada=0, n_vaga_disponivel=2),
        ]
    )
    faixas = calculos.vaga_por_faixa(df).set_index("faixa_horaria")
    assert faixas.loc["pico_manha", "taxa_ocupada"] == pytest.approx(0.75)
    assert faixas.loc["pico_manha", "taxa_lotado"] == pytest.approx(0.6)
    assert faixas.index.tolist() == ["madrugada", "pico_manha"]  # ordem do dia


def test_quente_por_temperatura_e_ar_separa_com_e_sem_ar():
    df = pd.DataFrame(
        [
            _celula(temperatura_c=29.6, n_quente_sem_ar=8, n_agradavel_sem_ar=2),
            _celula(hora=8, temperatura_c=30.2, n_quente_sem_ar=1, n_agradavel_sem_ar=1),
            _celula(temperatura_c=29.8, n_quente_ar_funcionando=1, n_agradavel_ar_funcionando=9),
            _celula(temperatura_c=24.0, n_quente_sem_ar=1, n_agradavel_sem_ar=1),  # poucos
        ]
    )
    pontos = calculos.quente_por_temperatura_e_ar(df, minimo=5).set_index("grupo")
    assert pontos.loc["Sem ar", "temperatura"] == 30
    assert pontos.loc["Sem ar", "taxa_quente"] == pytest.approx(9 / 12)
    assert pontos.loc["Ar funcionando", "taxa_quente"] == pytest.approx(0.1)
    assert len(pontos) == 2  # a faixa de 24 °C tem menos que o mínimo


def test_taxa_falha_ar_e_linhas_com_falha_recorrente():
    df = pd.DataFrame(
        [
            _celula(linha_codigo="A", n_ar_nao_funcionando=40, n_ar_funcionando=20),
            _celula(linha_codigo="B", n_ar_nao_funcionando=2, n_ar_funcionando=38),
        ]
    )
    assert calculos.taxa_falha_ar(df) == pytest.approx(42 / 100)

    ranking = calculos.falha_do_ar(df, minimo=30)
    assert calculos.linhas_com_falha_recorrente(ranking) == 1  # só a linha A passa de 30%


def test_taxa_falha_ar_sem_relatos_e_none():
    vazio = pd.DataFrame(columns=list(_celula().keys()))
    assert calculos.taxa_falha_ar(vazio) is None
    assert calculos.linhas_com_falha_recorrente(calculos.falha_do_ar(vazio)) == 0


def test_taxa_quente_por_ar_exige_minimo_por_grupo():
    df = pd.DataFrame(
        [
            _celula(
                n_quente_sem_ar=8,
                n_agradavel_sem_ar=2,
                n_quente_ar_funcionando=1,
                n_agradavel_ar_funcionando=1,
            ),  # ar funcionando só tem 2 informados
        ]
    )
    resultado = calculos.taxa_quente_por_ar(df, minimo=5)
    assert resultado["Sem ar"] == pytest.approx(0.8)
    assert resultado["Ar funcionando"] is None


def test_horas_acima_de():
    df = pd.DataFrame(
        [
            _celula(data=date(2026, 10, 1), hora=14, temperatura_c=32.0),
            _celula(data=date(2026, 10, 1), hora=14, temperatura_c=32.0, linha_codigo="B"),
            _celula(data=date(2026, 10, 1), hora=15, temperatura_c=29.0),
        ]
    )
    assert calculos.horas_acima_de(df, limite=31) == 1  # a hora 14 conta uma vez só

    vazio = pd.DataFrame(columns=list(_celula().keys()))
    assert calculos.horas_acima_de(vazio) == 0


def test_vaga_por_lotacao():
    df = pd.DataFrame(
        [
            _celula(n_vaga_ocupada_lotado=7, n_vaga_disponivel_lotado=3),
            _celula(n_vaga_ocupada_vazio=1, n_vaga_disponivel_vazio=9),
        ]
    )
    vaga = calculos.vaga_por_lotacao(df).set_index("lotacao")
    assert vaga.loc["lotado", "taxa_ocupada"] == pytest.approx(0.7)
    assert vaga.loc["vazio", "taxa_ocupada"] == pytest.approx(0.1)
    assert pd.isna(vaga.loc["moderado", "taxa_ocupada"])
    assert vaga.index.tolist() == ["vazio", "moderado", "lotado"]


def test_qualidade_no_periodo():
    qualidade = pd.DataFrame(
        {
            "data": [date(2026, 10, 1), date(2026, 10, 2)],
            "n_relatos_total": [100, 50],
            "n_validos": [90, 45],
            "n_removidos": [4, 1],
            "n_substituidos": [6, 4],
            "n_confirmacoes": [30, 10],
            "n_contestacoes": [10, 10],
        }
    )
    resumo = calculos.qualidade_no_periodo(qualidade, (date(2026, 10, 1), date(2026, 10, 1)))
    assert resumo["relatos"] == 100
    assert resumo["taxa_removidos"] == pytest.approx(0.04)
    assert resumo["taxa_contestacao"] == pytest.approx(0.25)


def test_sem_dados_nao_quebra():
    vazio = pd.DataFrame(columns=list(_celula().keys()))
    assert calculos.lotacao_linha_hora(vazio).empty
    assert calculos.falha_do_ar(vazio).empty
    assert calculos.quente_por_hora(vazio).empty
    assert calculos.indicadores(vazio)["relatos"] == 0


@pytest.mark.django_db
def test_carrega_so_da_camada_ouro(tmp_path):
    call_command("loaddata", "linhas_dev", verbosity=0)
    (tmp_path / "temperatura").mkdir()
    config = carregar_config()
    config.valores["periodo.dias"] = 1
    config.valores["usuarios.quantidade"] = 20
    gerar(config, fim=date(2026, 10, 1), pasta_temperatura=tmp_path / "temperatura")
    bronze.executar(tmp_path, agora=timezone.now())
    prata.executar()
    ouro.executar()

    por_hora = carregar()
    assert len(por_hora) > 0
    assert {"linha_codigo", "modal", "faixa_horaria", "n_lotado"} <= set(por_hora.columns)
    assert not {"usuario_id", "id", "email"} & set(por_hora.columns)
    assert por_hora["n_relatos"].dtype.kind == "i"  # tipos do NumPy, prontos para o Altair
