"""Painel do MobiColab (RD05, issue #60).

Rodar na raiz do repositório, com a ouro gerada (`gerar_mock` e `pipeline`):

    uv run --group dashboard streamlit run dados/dashboard/app.py

Lê só a camada ouro: agregados, nenhum relato ou usuário individual (RF06).
Os filtros da barra lateral valem para todas as abas.
"""

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
for caminho in (RAIZ / "src", RAIZ):
    if str(caminho) not in sys.path:
        sys.path.insert(0, str(caminho))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

import altair as alt  # noqa: E402
import streamlit as st  # noqa: E402
from django.conf import settings  # noqa: E402
from django.utils.html import escape  # noqa: E402

from dados.dashboard import calculos  # noqa: E402
from dados.dashboard.dados import carregar  # noqa: E402

DESTAQUE = "#1e3a8a"  # azul do app
CINZA = "#94a3b8"

st.set_page_config(
    page_title="Painel · MobiColab", page_icon=":material/directions_bus:", layout="wide"
)


@st.cache_data(ttl=600, show_spinner="Carregando a camada ouro…")
def dados():
    return carregar()


def porcentagem(valor):
    return "—" if valor is None else f"{valor:.0%}".replace(".", ",")


por_hora = dados()

# Volta para o site na mesma aba (st.link_button abriria outra aba).
st.markdown(
    f'<a href="{escape(settings.SITE_URL)}" target="_self" style="display:inline-block;'
    "padding:0.45rem 0.9rem;border:1px solid #1e3a8a;border-radius:0.375rem;"
    'color:#1e3a8a;font-weight:600;text-decoration:none">← Voltar para o MobiColab</a>',
    unsafe_allow_html=True,
)
st.title("Como está o transporte do Recife")
if por_hora.empty:
    st.warning("A camada ouro está vazia. Rode `gerar_mock` e `pipeline` e recarregue a página.")
    st.stop()

# ---------- Filtros (valem para todas as abas) ----------
with st.sidebar:
    st.header("Filtros")
    modais = st.multiselect(
        "Modal",
        sorted(por_hora["modal"].unique()),
        format_func=lambda m: calculos.NOME_MODAL.get(m, m),
        placeholder="Todos",
    )
    opcoes_linha = calculos.filtrar(por_hora, modais=modais)
    linhas = st.multiselect(
        "Linha", sorted(opcoes_linha["linha_codigo"].unique()), placeholder="Todas"
    )
    inicio, fim = por_hora["data"].min(), por_hora["data"].max()
    periodo = st.date_input(
        "Período", value=(inicio, fim), min_value=inicio, max_value=fim, format="DD/MM/YYYY"
    )
    faixas = st.multiselect(
        "Faixa horária",
        calculos.FAIXAS,
        format_func=calculos.NOME_FAIXA.get,
        placeholder="Todas",
    )

periodo = periodo if isinstance(periodo, tuple) and len(periodo) == 2 else (inicio, fim)
filtrado = calculos.filtrar(por_hora, modais, linhas, periodo, faixas)
resumo = calculos.indicadores(filtrado)

if resumo["so_mock"]:
    st.caption(
        "**DADOS MOCKADOS** — gerados por script para validar o painel. "
        "Não representam o comportamento dos passageiros."
    )
if not resumo["relatos"]:
    st.info("Nenhum relato com esses filtros. Amplie o período ou tire algum filtro.")
    st.stop()

visao, lotacao, clima, acessibilidade = st.tabs(
    ["Visão geral", "Lotação", "Climatização", "Acessibilidade"]
)

# ---------- Visão geral ----------
with visao:
    st.subheader("Como está o sistema no período escolhido?")
    a, b, c, d = st.columns(4)
    a.metric("Relatos válidos", f"{resumo['relatos']:,}".replace(",", "."))
    b.metric("Linhas com relato", resumo["linhas"])
    c.metric("Relatos de 'lotado'", porcentagem(resumo["taxa_lotado"]))
    d.metric("Dias no período", resumo["dias"])

    por_dia = filtrado.groupby("data", as_index=False)["n_relatos"].sum()
    st.altair_chart(
        alt.Chart(por_dia, title="Relatos por dia")
        .mark_bar(color=DESTAQUE)
        .encode(
            x=alt.X("data:T", title=None, axis=alt.Axis(format="%d/%m")),
            y=alt.Y("n_relatos:Q", title="relatos", axis=alt.Axis(format="d")),
            tooltip=[alt.Tooltip("data:T", format="%d/%m/%Y"), "n_relatos:Q"],
        )
        .properties(height=220),
        width="stretch",
    )

# ---------- Lotação (H1) ----------
with lotacao:
    st.subheader("Em que linhas e horários a lotação é pior?")
    mapa = calculos.lotacao_linha_hora(filtrado)
    st.altair_chart(
        alt.Chart(mapa)
        .mark_rect()
        .encode(
            x=alt.X("hora:O", title="hora (Recife)", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("linha_codigo:N", title="linha"),
            color=alt.Color(
                "taxa_lotado:Q",
                title="% lotado",
                scale=alt.Scale(scheme="reds", domain=[0, 1]),
                legend=alt.Legend(format="%"),
            ),
            tooltip=[
                alt.Tooltip("linha_codigo:N", title="linha"),
                alt.Tooltip("hora:O", title="hora"),
                alt.Tooltip("taxa_lotado:Q", title="lotado", format=".0%"),
                alt.Tooltip("n_relatos:Q", title="relatos"),
            ],
        )
        .properties(height=max(200, 44 * mapa["linha_codigo"].nunique())),
        width="stretch",
    )
    st.caption(
        "Cada célula é a fração dos relatos daquela linha e hora que disseram 'lotado'. "
        "Células claras com poucos relatos (passe o mouse) são pouco confiáveis."
    )

# ---------- Climatização (H2 e H3) ----------
with clima:
    st.subheader("Onde o ar-condicionado falha e quando o calor pesa?")
    esquerda, direita = st.columns(2)

    ranking = calculos.falha_do_ar(filtrado)
    with esquerda:
        st.markdown("**Falha do ar por linha**")
        if ranking.empty:
            st.info(f"Nenhuma linha com ao menos {calculos.MINIMO_AR} relatos de ar informado.")
        else:
            base = alt.Chart(ranking).encode(y=alt.Y("linha_codigo:N", sort="-x", title="linha"))
            barras = base.mark_bar(color=DESTAQUE).encode(
                x=alt.X(
                    "taxa:Q",
                    title="% de falha do ar",
                    scale=alt.Scale(domain=[0, 1]),
                    axis=alt.Axis(format="%"),
                ),
                tooltip=[
                    alt.Tooltip("linha_codigo:N", title="linha"),
                    alt.Tooltip("taxa:Q", title="falha", format=".0%"),
                    alt.Tooltip("ic_baixo:Q", title="IC 95% de", format=".0%"),
                    alt.Tooltip("ic_alto:Q", title="até", format=".0%"),
                    alt.Tooltip("informado:Q", title="relatos com ar informado"),
                ],
            )
            intervalo = base.mark_rule(color="black").encode(x="ic_baixo:Q", x2="ic_alto:Q")
            st.altair_chart(
                (barras + intervalo).properties(height=max(200, 44 * len(ranking))),
                width="stretch",
            )
        st.caption(
            "Só veículos climatizados com o ar informado. A taxa observada fica acima da real: "
            "quem está com o ar quebrado relata mais. O traço é o intervalo de confiança de 95%."
        )

    calor = calculos.quente_por_hora(filtrado)
    with direita:
        st.markdown("**Relatos de 'quente' × temperatura externa**")
        if calor.empty:
            st.info("Poucas horas com relatos de conforto térmico nesse filtro.")
        else:
            pontos = (
                alt.Chart(calor)
                .mark_circle(color=CINZA, opacity=0.6, size=40)
                .encode(
                    x=alt.X(
                        "temperatura_c:Q", title="temperatura (°C)", scale=alt.Scale(zero=False)
                    ),
                    y=alt.Y("taxa_quente:Q", title="% 'quente'", axis=alt.Axis(format="%")),
                    tooltip=[
                        alt.Tooltip("data:T", format="%d/%m"),
                        "hora:O",
                        alt.Tooltip("temperatura_c:Q", title="°C"),
                        alt.Tooltip("taxa_quente:Q", title="quente", format=".0%"),
                        alt.Tooltip("informado:Q", title="relatos"),
                    ],
                )
            )
            tendencia = pontos.transform_regression("temperatura_c", "taxa_quente").mark_line(
                color=DESTAQUE, size=3
            )
            st.altair_chart((pontos + tendencia).properties(height=300), width="stretch")
        st.caption(
            f"Cada ponto é uma hora com ao menos {calculos.MINIMO_CONFORTO} relatos de conforto "
            "térmico; a linha é a tendência."
        )

# ---------- Acessibilidade (H4) ----------
with acessibilidade:
    st.subheader("Quando a vaga PCD está ocupada?")
    vaga = calculos.vaga_por_faixa(filtrado)
    vaga["faixa"] = vaga["faixa_horaria"].map(calculos.NOME_FAIXA)
    vaga["rotulo"] = vaga["faixa_horaria"].map(calculos.ROTULO_FAIXA)
    ordem = [calculos.ROTULO_FAIXA[f] for f in calculos.FAIXAS]
    eixo_x = alt.X(
        "rotulo:N",
        sort=ordem,
        title=None,
        axis=alt.Axis(labelAngle=0, labelExpr="split(datum.label, '|')", labelLimit=0),
    )
    barras = (
        alt.Chart(vaga)
        .mark_bar(color=DESTAQUE, opacity=0.85)
        .encode(
            x=eixo_x,
            y=alt.Y(
                "taxa_ocupada:Q",
                title="% das vagas informadas como ocupadas",
                scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format="%"),
            ),
            tooltip=[
                "faixa:N",
                alt.Tooltip("taxa_ocupada:Q", title="vaga ocupada", format=".0%"),
                alt.Tooltip("informadas:Q", title="relatos com vaga informada"),
                alt.Tooltip("taxa_lotado:Q", title="lotado", format=".0%"),
            ],
        )
    )
    lotado = (
        alt.Chart(vaga)
        .mark_line(color="black", point=True, strokeDash=[4, 3])
        .encode(x=eixo_x, y="taxa_lotado:Q")
    )
    st.altair_chart((barras + lotado).properties(height=320), width="stretch")
    st.caption(
        "Barras: vaga PCD ocupada, entre quem informou a vaga. "
        "Linha tracejada: relatos de 'lotado' na mesma faixa."
    )

st.divider()
st.caption(
    "Fonte: camada ouro do pipeline do MobiColab (`ouro.relatos_por_hora`). "
    "Taxas calculadas a partir das contagens somadas no filtro."
)
