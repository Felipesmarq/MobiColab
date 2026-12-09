# RD10 — Documentação final da trilha de dados

> **Status: versão de 08/12/2026.** A seção 7 (validação com usuários) é preenchida depois do teste de uso (#70), e os links públicos entram com a publicação (#64). Requisito e critérios de aceite: RD10 em [`docs/spec.md`](../spec.md).

O MobiColab deixa passageiros do transporte público do Recife relatarem, em poucos toques, a lotação, o conforto térmico, o ar-condicionado e a vaga PCD do veículo em que estão. Outros passageiros consultam esses relatos antes de embarcar. A trilha de dados transforma os relatos em padrões que a Prefeitura pode usar.

**Os dados analisados aqui são mockados** ([ADR 0006](../decisoes/0006-mvp-sobre-dados-mockados.md)). O gerador é calibrado com fatos reais: a fração da frota com ar, a temperatura do INMET e as linhas do Grande Recife. Mas os padrões de comportamento foram programados nele. Os achados **validam o pipeline, a análise e o painel**, não o comportamento dos passageiros.

## 1. Entregáveis

| # | Entregável | Requisito | Onde está | Situação |
| --- | --- | --- | --- | --- |
| 1 | Plano de Análise de Dados | RD01 | [`01-plano-analise.md`](01-plano-analise.md) | Revisado com as fontes validadas e os resultados da EDA (#58) |
| 2 | Plano de Preparação de Dados | RD02, RD03 | [`02-plano-preparacao.md`](02-plano-preparacao.md) + [`dados/pipeline/`](../../dados/pipeline/) | Pronto |
| 3 | Análise Exploratória (EDA) | RD04 | [`dados/notebooks/03-eda.ipynb`](../../dados/notebooks/03-eda.ipynb) | Pronto |
| 4 | Dashboard, versão inicial | RD05 | [`dados/dashboard/`](../../dados/dashboard/) | Pronto |
| 5 | Proposta de Integração e Publicação | RD06 | [`05-proposta-publicacao.md`](05-proposta-publicacao.md) | Proposta registrada; publicação pendente (#64) |
| 6 | Dashboard consolidado | RD07 | [`dados/dashboard/`](../../dados/dashboard/) + [`06-decisoes-visuais.md`](06-decisoes-visuais.md) | Pronto no código; publicação (#64) e revisão do Design pendentes |
| 7 | Versão quase final (validação) | RD08 | `07-validacao.md` | Pendente (#70) |
| 8 | Storytelling e pitch | RD09 | `08-storytelling/` | Pendente (#72, #73) |
| 9 | Documentação final | RD10 | este documento + [`docs/decisoes/`](../decisoes/README.md) | Este documento |
| Bônus | Modelagem preditiva | RD11 | `dados/notebooks/10-modelagem.ipynb` | Pendente (#76) |

## 2. Dados

| Fonte | O que traz | Situação |
| --- | --- | --- |
| Relatos mockados | 28 dias (05/10 a 01/11/2026): 400 usuários, 25.511 relatos, 7.250 confirmações e 2.186 contestações | Gerados por `gerar_mock`, com cada parâmetro e sua fonte em `dados/mock/config.yaml` |
| [GTFS oficial do Grande Recife](https://www.transit.land/data/feeds/f-7nx-granderecife) | 400 linhas, 11 operadoras, 7.237 paradas e os itinerários | Validado ([ADR 0029](../decisoes/0029-gtfs-oficial-do-grande-recife.md)); importado com `importar_gtfs` |
| INMET, estação A301 (Recife) | Temperatura horária de 21/05 a 31/10/2026 (3.917 horas) | Validado; usado em 605 das 630 horas com relato da análise |

**Pipeline** ([ADR 0026](../decisoes/0026-desenho-do-pipeline.md)):
- **Bronze:** cópia imutável e versionada da origem.
- **Prata:** reconstruída do zero a partir da bronze, com fuso de Recife, domínios conferidos e remoções e substituições resolvidas.
- **Ouro:** só agregados, sem nenhum identificador de usuário.
- **Qualidade:** testes de contagem, nulos, domínio, unicidade e privacidade rodam a cada execução e no CI.

Na análise, 23.696 relatos válidos entram na ouro. Ficam de fora 660 removidos pela moderação e 1.156 substituídos pelo próprio autor.

## 3. Visualizações

**Da EDA** ([notebook](../../dados/notebooks/03-eda.ipynb)):

| Visualização | Captura |
| --- | --- |
| H1 · Taxa de "lotado" por linha e hora | ![Mapa de calor linha × hora](imagens/h1-lotacao-linha-hora.png) |
| H2 · Falha do ar por linha, com IC de 95% | ![Ranking de falha do ar](imagens/h2-falha-do-ar-por-linha.png) |
| H3 · "Quente" por temperatura, com e sem ar | ![Quente com e sem ar](imagens/h3-quente-com-e-sem-ar.png) |
| H4 · Vaga PCD ocupada por nível de lotação | ![Vaga por lotação](imagens/h4-vaga-por-lotacao.png) |
| H4 · Vaga PCD por faixa horária, com a lotação | ![Vaga por faixa](imagens/h4-vaga-por-faixa.png) |
| Campos opcionais não informados (mecanismo de falta) | ![Faltas](imagens/eda-campos-nao-informados.png) |
| Volume por linha, faixa e dia da semana | ![Volume](imagens/eda-volume.png) |
| Agrupamento das linhas pelo perfil de lotação | ![Agrupamento](imagens/eda-agrupamento-linhas.png) |
| Outliers de volume por linha e hora | ![Outliers](imagens/eda-outliers-volume.png) |

**Do painel** (Streamlit; as decisões de cada gráfico estão em [`06-decisoes-visuais.md`](06-decisoes-visuais.md)):

| Aba | Captura |
| --- | --- |
| Climatização | ![Painel, aba Climatização](imagens/painel-climatizacao.jpg) |
| Qualidade dos dados | ![Painel, aba Qualidade dos dados](imagens/painel-qualidade.jpg) |

O painel também tem as abas Visão geral, Lotação e Acessibilidade. Ele roda com `docker compose up --build` em <http://localhost:8501>, e o link público entra com a publicação (#64).

## 4. Principais insights

1. **Sem ar, o calor de fora entra no veículo.** Nos veículos sem ar, 60% dos relatos de conforto dizem "quente", e a taxa sobe 6,1 pontos percentuais a cada grau. Com o ar funcionando, são 17%, e a temperatura externa quase não pesa (0,9 ponto por grau). Com 84% da frota sem ar (RD01), é o argumento mais forte para a Prefeitura.
2. **Lotação tira a vaga PCD de quem precisa.** A vaga está ocupada em 16% dos relatos de veículo vazio, 32% de moderado e 69% de lotado.
3. **A lotação tem hora e lugar.** A taxa de "lotado" vai de 15% na madrugada para cerca de 64% nos picos das 6–8h e 17–19h. No pico, as linhas que passam por Terminal Integrado chegam a 72%, contra 59% das demais.
4. **A falha do ar varia entre linhas, mas a taxa observada engana.** Ela vai de 40% a 60% entre as linhas, enquanto o gerador usa 25%: quem está com o ar quebrado relata mais (falta não aleatória, RD02). Qualquer número de falha do ar precisa vir com esse aviso.

## 5. Hipóteses do RD01

| Hipótese | Resultado | Evidência |
| --- | --- | --- |
| **H1.** A lotação se concentra nos picos, nas linhas que chegam aos TIs | **Confirmada nos dados mockados** | V de Cramér lotação × faixa = 0,30; × terminal = 0,16; 72% × 59% de "lotado" no pico |
| **H2.** A falha do ar varia entre linhas e operadoras | **Confirmada entre linhas; inconclusiva por operadora** | V = 0,14; intervalos de 95% das pontas não se sobrepõem. As linhas da análise vêm sem operadora (fixture de desenvolvimento), embora o GTFS validado a traga |
| **H3.** "Quente" cresce com a temperatura, mais forte sem ar | **Confirmada nos dados mockados** | Spearman ρ = 0,76 no geral; sem ar ρ = 0,99 e +6,1 p.p./°C; com ar +0,9 p.p./°C |
| **H4.** A ocupação da vaga PCD acompanha a lotação | **Confirmada nos dados mockados** | V de Cramér vaga × lotação = 0,44; ocupada de 16% (vazio) a 69% (lotado) |

**Para passageiros reais, as quatro hipóteses seguem inconclusivas:** o gerador só devolve os padrões programados nele. O teste com relatos reais é a próxima etapa (spec, seção 12). O pipeline já marca cada relato como `mock` ou `real` (coluna `origem`), então o mesmo notebook e o mesmo painel servem para os dados reais.

## 6. Histórico de decisões

As 30 decisões estão em [`docs/decisoes/`](../decisoes/README.md), cada uma com contexto, alternativas e consequências, registradas no momento em que foram tomadas. As que mais moldaram a trilha de dados:

| ADR | Decisão |
| --- | --- |
| [0006](../decisoes/0006-mvp-sobre-dados-mockados.md) | MVP sobre dados mockados calibrados com dados reais |
| [0007](../decisoes/0007-eda-quatro-principios.md) | EDA organizada em quatro princípios (estrutural, distribucional, relacional, outliers) |
| [0008](../decisoes/0008-dashboard-streamlit-acoplado.md) | Dashboard em Streamlit acoplado ao Django |
| [0014](../decisoes/0014-soft-delete-auditavel.md) | Remoção de relato por soft delete auditável (o histórico alimenta o painel) |
| [0025](../decisoes/0025-trilha-de-dados-como-app-django.md) | Trilha de dados como app Django em `dados/` |
| [0026](../decisoes/0026-desenho-do-pipeline.md) | Desenho do pipeline bronze → prata → ouro |
| [0029](../decisoes/0029-gtfs-oficial-do-grande-recife.md) | GTFS oficial do Grande Recife como fonte de linhas e paradas (substitui a 0005) |
| [0030](../decisoes/0030-cache-do-status-sem-redis.md) | Cache do status com o cache do Django, sem Redis no MVP |

## 7. Validação com usuários

*A preencher depois do teste de uso (#70): roteiro, resultados por pessoa e tarefa, ajustes feitos e o que ficou para depois. Os detalhes ficam em `07-validacao.md`.*

## 8. Limitações e próximos passos

- **Dados mockados.** Os padrões foram programados; nenhum achado vale para passageiros reais até a coleta com usuários.
- **Falta não aleatória.** Ar, conforto e vaga PCD são opcionais, e quem informa tende a ter algo a reclamar. Taxas desses campos ficam superestimadas e sempre aparecem com o denominador.
- **Linhas da análise.** O mock usa as 5 linhas de desenvolvimento. O GTFS real está validado e importável, mas os relatos mockados não foram gerados sobre ele.
- **BRT.** O GTFS não distingue BRT de ônibus; a lista de linhas BRT foi pedida (spec, seção 12).
- **Usuários anômalos.** A ouro não tem identificador de usuário por privacidade. A detecção fica com a moderação, e uma tabela anônima de atividade é sugestão para depois (EDA, conclusão).

## 9. Como reproduzir

- **App, painel e dados de demonstração:** `docker compose up --build` (README, seção "Como rodar").
- **Análise registrada no notebook:** os passos estão na introdução do [notebook](../../dados/notebooks/03-eda.ipynb). São 28 dias terminando em 01/11/2026, com a temperatura do INMET convertida por `importar_inmet` antes do `gerar_mock` ([`dados/README.md`](../../dados/README.md)).
