"""Cálculos do painel (RD05), separados da tela para serem testados sem o Streamlit.

Tudo parte de `ouro.relatos_por_hora` (dia × hora × linha × sentido × origem).
Toda taxa é soma de numeradores dividida por soma de denominadores: média de
taxas daria o mesmo peso a uma hora com 2 relatos e a uma com 90.
"""

import numpy as np
import pandas as pd

FAIXAS = ["madrugada", "inicio_manha", "pico_manha", "entre_picos", "pico_tarde", "noite"]
NOME_FAIXA = {
    "madrugada": "Madrugada (0–4h)",
    "inicio_manha": "Início da manhã (5h)",
    "pico_manha": "Pico da manhã (6–8h)",
    "entre_picos": "Entre picos (9–16h)",
    "pico_tarde": "Pico da tarde (17–19h)",
    "noite": "Noite (20–23h)",
}
# Rótulo curto em duas linhas para eixos ("|" vira quebra de linha no gráfico).
ROTULO_FAIXA = {
    "madrugada": "Madrugada|0–4h",
    "inicio_manha": "Início manhã|5h",
    "pico_manha": "Pico manhã|6–8h",
    "entre_picos": "Entre picos|9–16h",
    "pico_tarde": "Pico tarde|17–19h",
    "noite": "Noite|20–23h",
}
NOME_MODAL = {"onibus": "Ônibus", "brt": "BRT", "metro": "Metrô"}
MINIMO_AR = 30  # relatos de ar informados para a linha entrar no ranking (EDA, H2)
MINIMO_CONFORTO = 10  # relatos de conforto na hora para virar ponto na dispersão (EDA, H3)


def filtrar(df, modais=None, linhas=None, periodo=None, faixas=None):
    """Aplica os filtros do painel; lista vazia ou None = sem filtro naquela dimensão."""
    mascara = pd.Series(True, index=df.index)
    if modais:
        mascara &= df["modal"].isin(modais)
    if linhas:
        mascara &= df["linha_codigo"].isin(linhas)
    if periodo:
        inicio, fim = periodo
        mascara &= (df["data"] >= inicio) & (df["data"] <= fim)
    if faixas:
        mascara &= df["faixa_horaria"].isin(faixas)
    return df[mascara]


def _taxa(numerador, denominador):
    """Taxa sem denominador fica vazia, não zero (README da trilha de dados)."""
    return np.where(denominador > 0, numerador / denominador.where(denominador > 0, 1), np.nan)


def indicadores(df):
    relatos = int(df["n_relatos"].sum())
    return {
        "relatos": relatos,
        "linhas": int(df.loc[df["n_relatos"] > 0, "linha_codigo"].nunique()),
        "taxa_lotado": df["n_lotado"].sum() / relatos if relatos else None,
        "dias": int(df["data"].nunique()),
        "so_mock": bool(len(df)) and set(df["origem"]) == {"mock"},
    }


def lotacao_linha_hora(df):
    """Taxa de 'lotado' por linha e hora do dia (H1)."""
    soma = df.groupby(["linha_codigo", "hora"], as_index=False)[["n_lotado", "n_relatos"]].sum()
    soma["taxa_lotado"] = _taxa(soma["n_lotado"], soma["n_relatos"])
    return soma


def falha_do_ar(df, minimo=MINIMO_AR, z=1.96):
    """Taxa de 'não funcionando' entre veículos climatizados informados, por linha (H2).

    O denominador é só funcionando + não funcionando: "sem ar" não é falha. A taxa
    observada superestima a real, porque quem tem o ar quebrado relata mais (MNAR).
    """
    colunas = ["linha_codigo", "n_ar_nao_funcionando", "informado", "taxa", "ic_baixo", "ic_alto"]
    soma = df.groupby("linha_codigo", as_index=False)[
        ["n_ar_nao_funcionando", "n_ar_funcionando"]
    ].sum()
    soma["informado"] = soma["n_ar_nao_funcionando"] + soma["n_ar_funcionando"]
    soma = soma[soma["informado"] >= minimo].copy()
    if soma.empty:
        return pd.DataFrame(columns=colunas)
    n, p = soma["informado"], soma["n_ar_nao_funcionando"] / soma["informado"]
    centro = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    margem = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    soma["taxa"], soma["ic_baixo"], soma["ic_alto"] = p, centro - margem, centro + margem
    return soma.sort_values("taxa", ascending=False)[colunas].reset_index(drop=True)


def quente_por_hora(df, minimo=MINIMO_CONFORTO):
    """Uma linha por hora do período: temperatura externa e taxa de 'quente' (H3)."""
    if df.empty:
        return pd.DataFrame(columns=["data", "hora", "temperatura_c", "informado", "taxa_quente"])
    soma = df.groupby(["data", "hora"], as_index=False).agg(
        temperatura_c=("temperatura_c", "first"),
        n_quente=("n_quente", "sum"),
        n_frio=("n_frio", "sum"),
        n_agradavel=("n_agradavel", "sum"),
    )
    soma["informado"] = soma[["n_quente", "n_frio", "n_agradavel"]].sum(axis=1)
    soma = soma[(soma["informado"] >= minimo) & soma["temperatura_c"].notna()].copy()
    soma["taxa_quente"] = soma["n_quente"] / soma["informado"]
    return soma[["data", "hora", "temperatura_c", "informado", "taxa_quente"]].reset_index(
        drop=True
    )


def vaga_por_faixa(df):
    """Ocupação da vaga PCD e taxa de 'lotado' por faixa horária, na ordem do dia (H4)."""
    soma = df.groupby("faixa_horaria", as_index=False)[
        ["n_vaga_ocupada", "n_vaga_disponivel", "n_lotado", "n_relatos"]
    ].sum()
    soma["informadas"] = soma["n_vaga_ocupada"] + soma["n_vaga_disponivel"]
    soma["taxa_ocupada"] = _taxa(soma["n_vaga_ocupada"], soma["informadas"])
    soma["taxa_lotado"] = _taxa(soma["n_lotado"], soma["n_relatos"])
    soma["ordem"] = soma["faixa_horaria"].map(FAIXAS.index)
    return soma.sort_values("ordem").drop(columns="ordem").reset_index(drop=True)


GRUPOS_AR = {"Sem ar": "sem_ar", "Ar funcionando": "ar_funcionando"}
LOTACOES = ["vazio", "moderado", "lotado"]


def quente_por_temperatura_e_ar(df, minimo=MINIMO_CONFORTO):
    """Taxa de 'quente' por grau de temperatura, separada por sem ar e ar funcionando (H3).

    Usa os cruzamentos conforto × ar da ouro. Agrupa por grau (arredondado) e não por
    hora, porque relatos com o ar informado são poucos em cada hora.
    """
    colunas = ["grupo", "temperatura", "informado", "taxa_quente"]
    if df.empty:
        return pd.DataFrame(columns=colunas)
    base = df[df["temperatura_c"].notna()].assign(temperatura=lambda d: d["temperatura_c"].round())
    partes = []
    for grupo, sufixo in GRUPOS_AR.items():
        soma = base.groupby("temperatura", as_index=False)[
            [f"n_quente_{sufixo}", f"n_agradavel_{sufixo}", f"n_frio_{sufixo}"]
        ].sum()
        soma["informado"] = soma[
            [f"n_quente_{sufixo}", f"n_agradavel_{sufixo}", f"n_frio_{sufixo}"]
        ].sum(axis=1)
        soma = soma[soma["informado"] >= minimo].copy()
        soma["taxa_quente"] = soma[f"n_quente_{sufixo}"] / soma["informado"]
        soma["grupo"] = grupo
        partes.append(soma[colunas])
    return pd.concat(partes, ignore_index=True)


def vaga_por_lotacao(df):
    """Vaga PCD ocupada por nível de lotação, relato a relato (H4, cruzamentos da ouro)."""
    linhas = []
    for lotacao in LOTACOES:
        ocupada = int(df[f"n_vaga_ocupada_{lotacao}"].sum()) if len(df) else 0
        disponivel = int(df[f"n_vaga_disponivel_{lotacao}"].sum()) if len(df) else 0
        informadas = ocupada + disponivel
        linhas.append(
            {
                "lotacao": lotacao,
                "informadas": informadas,
                "taxa_ocupada": ocupada / informadas if informadas else np.nan,
            }
        )
    return pd.DataFrame(linhas)


def qualidade_no_periodo(qualidade, periodo=None):
    """Resumo da página de qualidade a partir de `ouro.qualidade_diaria` (só o período filtra)."""
    if periodo:
        inicio, fim = periodo
        qualidade = qualidade[(qualidade["data"] >= inicio) & (qualidade["data"] <= fim)]
    relatos = int(qualidade["n_relatos_total"].sum())
    votos = int(qualidade["n_confirmacoes"].sum() + qualidade["n_contestacoes"].sum())
    return {
        "relatos": relatos,
        "validos": int(qualidade["n_validos"].sum()),
        "taxa_removidos": qualidade["n_removidos"].sum() / relatos if relatos else None,
        "taxa_substituidos": qualidade["n_substituidos"].sum() / relatos if relatos else None,
        "taxa_contestacao": qualidade["n_contestacoes"].sum() / votos if votos else None,
    }
