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
# O Streamlit acrescenta a pasta do script a sys.path. O pacote dados/ deve
# vir antes dela para evitar que dashboard/dados.py seja importado como dados.
for caminho in (str(RAIZ / "src"), str(RAIZ)):
    if caminho in sys.path:
        sys.path.remove(caminho)
    sys.path.insert(0, caminho)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

import altair as alt  # noqa: E402
import streamlit as st  # noqa: E402
from django.conf import settings  # noqa: E402
from django.db import transaction  # noqa: E402
from django.utils.html import escape  # noqa: E402

from dados.dashboard import calculos  # noqa: E402
from dados.dashboard.dados import carregar, carregar_qualidade  # noqa: E402

DESTAQUE = "#1d6434"
BEGE = "#e6d6be"
MARROM = "#44371a"
MARROM_MEDIO = "#8a7350"
NOME_ORIGEM = {"real": "Reais", "mock": "Simulados"}

st.set_page_config(
    page_title="Painel · MobiColab", page_icon=":material/directions_bus:", layout="wide"
)


@st.cache_data(ttl=600, show_spinner="Carregando a camada ouro…")
def dados():
    with transaction.atomic():
        return carregar(), carregar_qualidade()


def porcentagem(valor):
    return "—" if valor is None else f"{valor:.0%}".replace(".", ",")


por_hora, qualidade_base = dados()
base_filtros = por_hora if qualidade_base.empty else qualidade_base

# CSS do tema (RF06): cards de indicador como no canvas e 2 colunas em telas
# pequenas (celular), já que o Streamlit só dá colunas de largura fixa.
st.markdown(
    """<style>
    [data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #ded0b8; border-radius: 14px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05); padding: 1rem 1.25rem;
    }
    [data-testid="stMetricValue"] { white-space: normal; }
    @media (max-width: 480px) {
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: 0.6rem; }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            min-width: 45% !important; flex: 1 1 45% !important;
        }
    }
    </style>""",
    unsafe_allow_html=True,
)

# Volta para o site na mesma aba (st.link_button abriria outra aba).
st.markdown(
    f'<a href="{escape(settings.SITE_URL)}" target="_self" style="display:inline-block;'
    "padding:0.45rem 0.9rem;border:1px solid #1d6434;border-radius:0.375rem;"
    'color:#1d6434;font-weight:600;text-decoration:none">← Voltar para o MobiColab</a>',
    unsafe_allow_html=True,
)
st.title("Como está o transporte do Recife")
if base_filtros.empty:
    st.button("Atualizar dados", on_click=dados.clear)
    st.warning("A camada ouro está vazia. Rode `gerar_mock` e `pipeline` e recarregue a página.")
    st.stop()

# ---------- Barra lateral: marca, filtros (valem para todas as abas) e aviso ----------
with st.sidebar:
    st.markdown(
        '<div style="display:flex;align-items:center;gap:10px;padding:0.25rem 0 0.75rem">'
        '<span style="width:32px;height:32px;border-radius:8px;background:#1d6434;'
        "flex:0 0 auto;display:flex;align-items:center;justify-content:center;"
        'color:#fff;font-size:16px">🚌</span>'
        '<span style="display:flex;flex-direction:column;line-height:1.2">'
        '<span style="font-size:14px;font-weight:600">MobiColab</span>'
        '<span style="font-size:12px;color:#665944">Painel de dados · Recife</span>'
        "</span></div>",
        unsafe_allow_html=True,
    )
    st.divider()
    st.button("Atualizar dados", on_click=dados.clear)

    st.markdown(
        '<div style="display:flex;align-items:baseline;justify-content:space-between">'
        '<span style="font-size:12px;font-weight:500;color:#665944">FILTROS</span>'
        '<span style="font-size:12px;color:#665944">valem para todas as abas</span>'
        "</div>",
        unsafe_allow_html=True,
    )
    origens = [origem for origem in NOME_ORIGEM if origem in base_filtros["origem"].values]
    origem = st.selectbox("Origem dos relatos", origens, format_func=NOME_ORIGEM.get)
    dados_da_origem = calculos.filtrar(base_filtros, origem=origem)
    modais = st.multiselect(
        "Modal",
        sorted(dados_da_origem["modal"].unique()),
        format_func=lambda m: calculos.NOME_MODAL.get(m, m),
        placeholder="Todos",
    )
    opcoes_linha = calculos.filtrar(dados_da_origem, modais=modais)
    linhas = st.multiselect(
        "Linha", sorted(opcoes_linha["linha_codigo"].unique()), placeholder="Todas"
    )
    inicio, fim = dados_da_origem["data"].min(), dados_da_origem["data"].max()
    periodo = st.date_input(
        "Período", value=(inicio, fim), min_value=inicio, max_value=fim, format="DD/MM/YYYY"
    )
    faixas = st.multiselect(
        "Faixa horária",
        calculos.FAIXAS,
        format_func=calculos.NOME_FAIXA.get,
        placeholder="Todas",
    )

    st.markdown(
        '<div style="margin-top:0.75rem;padding:0.75rem;border:1px solid #ded0b8;'
        'border-radius:10px;background:#ffffff;display:flex;gap:8px">'
        '<span aria-hidden="true">🔒</span>'
        '<span style="font-size:12px;line-height:1.5;color:#665944">'
        "Só números agregados. Nenhum relato ou passageiro individual aparece aqui."
        "</span></div>",
        unsafe_allow_html=True,
    )

periodo = (periodo[0], periodo[-1]) if periodo else (inicio, fim)
filtros = dict(modais=modais, linhas=linhas, periodo=periodo, faixas=faixas, origem=origem)
filtrado = calculos.filtrar(por_hora, **filtros)
qualidade_filtrada = calculos.filtrar(qualidade_base, **filtros)
resumo = calculos.indicadores(filtrado)

if origem == "mock":
    st.caption(
        "**DADOS MOCKADOS** — gerados por script para validar o painel. "
        "Não representam o comportamento dos passageiros."
    )
else:
    st.caption("**RELATOS REAIS** — enviados por usuários do MobiColab.")
if filtrado.empty and qualidade_filtrada.empty:
    st.info("Nenhum relato com esses filtros. Amplie o período ou tire algum filtro.")
    st.stop()
if filtrado.empty:
    st.info("O recorte contém apenas relatos excluídos da análise. Consulte Qualidade dos dados.")

visao, lotacao, clima, acessibilidade, qualidade = st.tabs(
    ["Visão geral", "Lotação", "Climatização", "Acessibilidade", "Qualidade dos dados"]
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
            x=alt.X(
                "data:O",
                timeUnit="yearmonthdate",
                title=None,
                axis=alt.Axis(format="%d/%m", labelAngle=0, labelOverlap="greedy"),
            ),
            y=alt.Y("n_relatos:Q", title="relatos", axis=alt.Axis(format="d")),
            tooltip=[alt.Tooltip("data:T", format="%d/%m/%Y"), "n_relatos:Q"],
        )
        .properties(height=220),
        width="stretch",
    )
    st.caption(
        "Os números grandes dão a ordem de grandeza do período. As barras mostram o "
        "ritmo da semana: picos e quedas são volume de relatos, não lotação."
    )

# ---------- Lotação (H1) ----------
with lotacao:
    st.subheader("Em que linhas e horários a lotação é pior?")
    mapa = calculos.lotacao_linha_hora(filtrado)
    linha_pico = calculos.linha_mais_lotada(mapa)
    hora_pico = calculos.horario_mais_cheio(mapa)
    faixa_calma = calculos.faixa_mais_tranquila(filtrado)
    sem_relatos = "sem relatos no período"

    a, b, c, d = st.columns(4)
    a.metric(
        "Relatos 'Lotado'",
        porcentagem(resumo["taxa_lotado"]),
        help="De todos os relatos de lotação no período.",
    )
    b.metric(
        "Linha mais lotada",
        linha_pico[0] if linha_pico else "—",
        help=f"{porcentagem(linha_pico[1])} de 'lotado'" if linha_pico else sem_relatos,
    )
    c.metric(
        "Horário mais cheio",
        f"{hora_pico[0]:02d}h" if hora_pico else "—",
        help=f"{porcentagem(hora_pico[1])} de 'lotado' nessa hora" if hora_pico else sem_relatos,
    )
    d.metric(
        "Faixa mais tranquila",
        calculos.NOME_FAIXA[faixa_calma[0]].split(" (")[0] if faixa_calma else "—",
        help=f"{porcentagem(faixa_calma[1])} de 'lotado'" if faixa_calma else sem_relatos,
    )

    if mapa.empty:
        st.info(
            "Nenhuma célula com relatos suficientes para esse filtro. "
            "Amplie o período ou tire algum filtro."
        )
    else:
        st.altair_chart(
            alt.Chart(mapa)
            .mark_rect()
            .encode(
                x=alt.X("hora:O", title="hora (Recife)", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("linha_codigo:N", title="linha"),
                color=alt.Color(
                    "taxa_lotado:Q",
                    title="% lotado",
                    scale=alt.Scale(domain=[0, 1], range=[BEGE, MARROM]),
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
            f"Células com menos de {calculos.MINIMO_CELULA} relatos ficam em branco: não há "
            "dados suficientes ali."
        )

# ---------- Climatização (H2 e H3) ----------
with clima:
    st.subheader("Onde o ar-condicionado falha e quando o calor pesa?")

    ranking = calculos.falha_do_ar(filtrado)
    taxa_quente_ar = calculos.taxa_quente_por_ar(filtrado)
    sem_dados_quente = "sem relatos suficientes"

    a, b, c, d = st.columns(4)
    a.metric(
        "Ar não funcionando",
        porcentagem(calculos.taxa_falha_ar(filtrado)),
        help="Dos relatos com o ar informado, no período.",
    )
    b.metric(
        "Linhas com falha recorrente",
        calculos.linhas_com_falha_recorrente(ranking),
        help="30% ou mais de relatos de falha do ar.",
    )
    c.metric(
        "'Quente' sem ar-condicionado",
        porcentagem(taxa_quente_ar["Sem ar"]) if taxa_quente_ar["Sem ar"] is not None else "—",
        help=(
            f"Contra {porcentagem(taxa_quente_ar['Ar funcionando'])} com ar funcionando."
            if taxa_quente_ar["Ar funcionando"] is not None
            else sem_dados_quente
        ),
    )
    d.metric(
        f"Horas acima de {calculos.LIMITE_QUENTE_C} °C",
        calculos.horas_acima_de(filtrado),
        help="No período filtrado.",
    )

    esquerda, direita = st.columns(2)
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
            "A taxa usa relatos de veículos climatizados com o estado do ar informado. "
            "Na simulação, o preenchimento é mais frequente quando o ar falha. "
            "O traço marca o intervalo de confiança de 95%."
        )

    calor = calculos.quente_por_temperatura_e_ar(filtrado)
    with direita:
        st.markdown("**Relatos de 'quente' por temperatura, com e sem ar**")
        if calor.empty:
            st.info("Poucos relatos de conforto com o ar informado nesse filtro.")
        else:
            st.altair_chart(
                alt.Chart(calor)
                .mark_line(point=True, strokeWidth=3)
                .encode(
                    x=alt.X(
                        "temperatura:Q",
                        title="temperatura externa (°C)",
                        scale=alt.Scale(zero=False),
                    ),
                    y=alt.Y(
                        "taxa_quente:Q",
                        title="% 'quente'",
                        scale=alt.Scale(domain=[0, 1]),
                        axis=alt.Axis(format="%"),
                    ),
                    color=alt.Color(
                        "grupo:N",
                        title=None,
                        scale=alt.Scale(
                            domain=list(calculos.GRUPOS_AR), range=[DESTAQUE, MARROM_MEDIO]
                        ),
                        legend=alt.Legend(orient="top"),
                    ),
                    tooltip=[
                        "grupo:N",
                        alt.Tooltip("temperatura:Q", title="°C"),
                        alt.Tooltip("taxa_quente:Q", title="quente", format=".0%"),
                        alt.Tooltip("informado:Q", title="relatos"),
                    ],
                )
                .properties(height=300),
                width="stretch",
            )
        st.caption(
            "Cada linha compara a proporção de relatos de quente por condição do ar. "
            f"Cada ponto junta os relatos daquele grau (mínimo de "
            f"{calculos.MINIMO_CONFORTO})."
        )

# ---------- Acessibilidade (H4) ----------
with acessibilidade:
    st.subheader("Quando a vaga PCD está ocupada?")

    taxa_pico, taxa_fora_pico = calculos.taxa_ocupada_pico_e_fora(filtrado)
    modal_critico = calculos.modal_mais_critico(filtrado)
    sem_dados_vaga = "sem relatos suficientes"

    a, b, c, d = st.columns(4)
    a.metric(
        "Relatos sobre a vaga PCD",
        porcentagem(calculos.taxa_informada_vaga(filtrado)),
        help="De todos os relatos do período.",
    )
    b.metric(
        "Ocupada nos picos",
        porcentagem(taxa_pico),
        help="Faixas de pico da manhã e da tarde.",
    )
    c.metric(
        "Ocupada fora do pico",
        porcentagem(taxa_fora_pico),
        help="Demais faixas horárias.",
    )
    d.metric(
        "Modal mais crítico",
        calculos.NOME_MODAL.get(modal_critico[0], modal_critico[0]) if modal_critico else "—",
        help=f"{porcentagem(modal_critico[1])} ocupada no período"
        if modal_critico
        else sem_dados_vaga,
    )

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

    st.markdown("**Vaga ocupada por nível de lotação**")
    por_lotacao = calculos.vaga_por_lotacao(filtrado)
    base = alt.Chart(por_lotacao).encode(
        x=alt.X(
            "lotacao:N",
            sort=calculos.LOTACOES,
            title="lotação informada no relato",
            axis=alt.Axis(labelAngle=0),
        ),
        y=alt.Y(
            "taxa_ocupada:Q",
            title="% vaga ocupada",
            scale=alt.Scale(domain=[0, 1]),
            axis=alt.Axis(format="%"),
        ),
    )
    st.altair_chart(
        (
            base.mark_bar(color=DESTAQUE).encode(
                opacity=alt.Opacity(
                    "lotacao:N",
                    sort=calculos.LOTACOES,
                    scale=alt.Scale(range=[0.35, 1]),
                    legend=None,
                ),
                tooltip=[
                    alt.Tooltip("lotacao:N", title="lotação"),
                    alt.Tooltip("taxa_ocupada:Q", title="vaga ocupada", format=".0%"),
                    alt.Tooltip("informadas:Q", title="relatos com vaga informada"),
                ],
            )
            + base.mark_text(dy=-8).encode(text=alt.Text("taxa_ocupada:Q", format=".0%"))
        ).properties(height=260),
        width="stretch",
    )
    st.caption("Proporção de vagas ocupadas entre os relatos que informaram a vaga.")

# ---------- Qualidade dos dados ----------
with qualidade:
    st.subheader("Dá para confiar nos números?")
    if qualidade_base.empty:
        st.warning(
            "Rode `python manage.py pipeline` para gerar os dados de qualidade por faixa "
            "e clique em Atualizar dados."
        )
    else:
        q = calculos.qualidade_no_periodo(qualidade_filtrada)
        a, b, c, d = st.columns(4)
        a.metric("Relatos recebidos", f"{q['relatos']:,}".replace(",", "."))
        b.metric("Removidos", porcentagem(q["taxa_removidos"]))
        c.metric("Substituídos", porcentagem(q["taxa_substituidos"]))
        d.metric("Contestações", porcentagem(q["taxa_contestacao"]))
        nomes = {
            "n_validos": "válidos",
            "n_substituidos": "substituídos",
            "n_removidos": "removidos",
            "n_fora_do_dominio": "fora do padrão",
        }
        diaria = qualidade_filtrada.groupby("data", as_index=False)[list(nomes)].sum()
        situacao = diaria.melt(
            id_vars="data",
            value_vars=list(nomes),
            var_name="situacao",
            value_name="relatos",
        )
        situacao["situacao"] = situacao["situacao"].map(nomes)
        st.altair_chart(
            alt.Chart(situacao, title="Relatos por dia e o que aconteceu com eles")
            .mark_bar()
            .encode(
                x=alt.X(
                    "data:O",
                    timeUnit="yearmonthdate",
                    title=None,
                    axis=alt.Axis(format="%d/%m", labelAngle=0, labelOverlap="greedy"),
                ),
                y=alt.Y("relatos:Q", title="relatos", axis=alt.Axis(format="d")),
                color=alt.Color(
                    "situacao:N",
                    title=None,
                    scale=alt.Scale(
                        domain=list(nomes.values()), range=[DESTAQUE, "#b69b72", "#b91c1c", MARROM]
                    ),
                    legend=alt.Legend(orient="top"),
                ),
                tooltip=[alt.Tooltip("data:T", format="%d/%m/%Y"), "situacao:N", "relatos:Q"],
            )
            .properties(height=260),
            width="stretch",
        )
        st.caption(
            "Cada relato entra uma vez. A remoção pela moderação tem prioridade sobre a "
            "substituição pelo autor. Contestações são a fração de votos negativos entre "
            "as confirmações e contestações dos relatos válidos."
        )

        with st.container(border=True):
            st.markdown("##### Como ler esta página")
            st.caption("O que cada número diz sobre a confiança")
            st.markdown(
                "- **Cobertura baixa** quer dizer que muitas linhas não têm relato: os "
                "rankings das outras abas falam só das linhas cobertas.\n"
                "- **Confirmação** é o sinal mais forte de que o relato bate com a "
                "realidade.\n"
                "- **Contestação alta** numa linha pode indicar relatos antigos ou abuso: "
                "vale olhar a fila de moderação."
            )

st.divider()
st.caption(
    "Fonte: camada ouro do pipeline do MobiColab (`ouro.relatos_por_hora` e "
    "`ouro.qualidade_por_faixa`). "
    "Taxas calculadas a partir das contagens somadas no filtro."
)
