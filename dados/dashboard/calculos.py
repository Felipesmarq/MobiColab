"""Cálculos do painel (RD05), separados da tela para serem testados sem o Streamlit.

As análises leem `ouro.relatos_por_hora`. A aba Qualidade lê também
`ouro.qualidade_por_faixa`, que inclui relatos excluídos das análises.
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
MINIMO_CELULA = 5  # relatos mínimos pra célula do mapa de calor não ficar em branco (RF06, H1)


def filtrar(df, modais=None, linhas=None, periodo=None, faixas=None, origem=None):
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
    if origem:
        mascara &= df["origem"].eq(origem)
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


def lotacao_linha_hora(df, minimo=MINIMO_CELULA):
    """Taxa de 'lotado' por linha e hora do dia (H1).

    Células com menos de `minimo` relatos saem do resultado e ficam em branco
    no mapa de calor, para não sugerir uma certeza que não existe.
    """
    soma = df.groupby(["linha_codigo", "hora"], as_index=False)[["n_lotado", "n_relatos"]].sum()
    soma = soma[soma["n_relatos"] >= minimo].reset_index(drop=True)
    soma["taxa_lotado"] = _taxa(soma["n_lotado"], soma["n_relatos"])
    return soma


def linha_mais_lotada(mapa):
    """Linha com a maior taxa de 'lotado' entre as células com relatos suficientes (H1)."""
    if mapa.empty:
        return None
    por_linha = mapa.groupby("linha_codigo", as_index=False)[["n_lotado", "n_relatos"]].sum()
    por_linha["taxa_lotado"] = _taxa(por_linha["n_lotado"], por_linha["n_relatos"])
    linha = por_linha.sort_values("taxa_lotado", ascending=False).iloc[0]
    return linha["linha_codigo"], linha["taxa_lotado"]


def horario_mais_cheio(mapa):
    """Hora do dia com a maior taxa de 'lotado', somando todas as linhas (H1)."""
    if mapa.empty:
        return None
    por_hora = mapa.groupby("hora", as_index=False)[["n_lotado", "n_relatos"]].sum()
    por_hora["taxa_lotado"] = _taxa(por_hora["n_lotado"], por_hora["n_relatos"])
    hora = por_hora.sort_values("taxa_lotado", ascending=False).iloc[0]
    return int(hora["hora"]), hora["taxa_lotado"]


def faixa_mais_tranquila(df, minimo=MINIMO_CELULA):
    """Faixa horária com a menor taxa de 'lotado', entre as com relatos suficientes (H1)."""
    por_faixa = df.groupby("faixa_horaria", as_index=False)[["n_lotado", "n_relatos"]].sum()
    por_faixa = por_faixa[por_faixa["n_relatos"] >= minimo]
    if por_faixa.empty:
        return None
    por_faixa["taxa_lotado"] = _taxa(por_faixa["n_lotado"], por_faixa["n_relatos"])
    faixa = por_faixa.sort_values("taxa_lotado").iloc[0]
    return faixa["faixa_horaria"], faixa["taxa_lotado"]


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
LIMITE_QUENTE_C = 31  # °C a partir do qual uma hora entra no card "horas acima de" (H3)


def taxa_falha_ar(df):
    """Taxa geral de 'não funcionando' entre os relatos com ar informado (H2)."""
    informado = int(df["n_ar_nao_funcionando"].sum() + df["n_ar_funcionando"].sum())
    return (df["n_ar_nao_funcionando"].sum() / informado) if informado else None


def linhas_com_falha_recorrente(ranking, limite=0.3):
    """Quantas linhas do ranking de `falha_do_ar` têm taxa de falha >= `limite` (H2)."""
    return int((ranking["taxa"] >= limite).sum()) if len(ranking) else 0


def taxa_quente_por_ar(df, minimo=MINIMO_CONFORTO):
    """Taxa geral de 'quente' por grupo (sem ar / ar funcionando), sem separar por grau (H3)."""
    resultado = {}
    for grupo, sufixo in GRUPOS_AR.items():
        quente = int(df[f"n_quente_{sufixo}"].sum())
        informado = int(quente + df[f"n_agradavel_{sufixo}"].sum() + df[f"n_frio_{sufixo}"].sum())
        resultado[grupo] = (quente / informado) if informado >= minimo else None
    return resultado


def horas_acima_de(df, limite=LIMITE_QUENTE_C):
    """Quantidade de horas distintas no período com temperatura acima de `limite` (H3)."""
    if df.empty:
        return 0
    pares = df.loc[df["temperatura_c"] > limite, ["data", "hora"]].drop_duplicates()
    return int(len(pares))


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


PICOS = {"pico_manha", "pico_tarde"}


def taxa_informada_vaga(df):
    """Fração de todos os relatos que informaram a vaga PCD (H4)."""
    relatos = int(df["n_relatos"].sum())
    informado = int(df["n_vaga_ocupada"].sum() + df["n_vaga_disponivel"].sum())
    return (informado / relatos) if relatos else None


def _taxa_ocupada(df):
    informadas = int(df["n_vaga_ocupada"].sum() + df["n_vaga_disponivel"].sum())
    return (df["n_vaga_ocupada"].sum() / informadas) if informadas else None


def taxa_ocupada_pico_e_fora(df):
    """Taxa de vaga ocupada nos picos (manhã e tarde) e fora deles (H4)."""
    no_pico = df["faixa_horaria"].isin(PICOS)
    return _taxa_ocupada(df[no_pico]), _taxa_ocupada(df[~no_pico])


def modal_mais_critico(df):
    """Modal com a maior taxa de vaga ocupada, entre os com a vaga informada (H4)."""
    por_modal = df.groupby("modal", as_index=False)[["n_vaga_ocupada", "n_vaga_disponivel"]].sum()
    por_modal["informadas"] = por_modal["n_vaga_ocupada"] + por_modal["n_vaga_disponivel"]
    por_modal = por_modal[por_modal["informadas"] > 0]
    if por_modal.empty:
        return None
    por_modal["taxa"] = por_modal["n_vaga_ocupada"] / por_modal["informadas"]
    linha = por_modal.sort_values("taxa", ascending=False).iloc[0]
    return linha["modal"], linha["taxa"]


def qualidade_no_periodo(qualidade, periodo=None):
    """Soma os indicadores do recorte para a aba Qualidade dos dados."""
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
