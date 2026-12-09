"""Leitura dos dados do painel: só a camada ouro (RD03, RF06)."""

import pandas as pd

from dados.pipeline import banco
from dados.pipeline.esquemas import OURO_QUALIDADE_POR_FAIXA, OURO_RELATOS_POR_HORA


def carregar():
    """`ouro.relatos_por_hora` com tipos do NumPy (o Altair não lida com Int64/boolean)."""
    return _numpy(banco.ler(OURO_RELATOS_POR_HORA))


def carregar_qualidade():
    """Situações e votos por recorte, para a aba Qualidade dos dados."""
    return _numpy(banco.ler(OURO_QUALIDADE_POR_FAIXA))


def _numpy(df):
    for coluna in df.columns:
        tipo = df[coluna].dtype
        if isinstance(tipo, pd.BooleanDtype):
            df[coluna] = df[coluna].fillna(False).astype(bool)
        elif isinstance(tipo, pd.api.extensions.ExtensionDtype) and tipo.kind in "iuf":
            sem_falta = not df[coluna].isna().any() and tipo.kind != "f"
            df[coluna] = df[coluna].astype("int64" if sem_falta else "float64")
    return df
