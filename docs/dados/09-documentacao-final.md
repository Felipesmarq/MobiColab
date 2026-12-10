# RD10 — Documentação final da trilha de dados

> **Entrega de Análise e Visualização de Dados.** O site e o painel rodam localmente. A publicação pública e o teste com o público-alvo ficaram fora do escopo desta entrega. [Critérios do RD10](../spec.md#rd10--documentação-final)

O MobiColab deixa passageiros do transporte público do Recife relatarem, em poucos toques, a lotação, o conforto térmico, o ar-condicionado e a vaga PCD do veículo em que estão. Outros passageiros consultam esses relatos antes de embarcar. A trilha de dados transforma os relatos em padrões que a Prefeitura pode usar.

**Os relatos analisados são simulados.** O gerador incorpora referências externas como a fração da frota com ar e a temperatura do INMET. Os padrões de lotação, conforto e acessibilidade foram definidos no gerador. A análise demonstra o funcionamento do pipeline e das visualizações. [ADR 0006](../decisoes/0006-mvp-sobre-dados-mockados.md)

## 1. Entregáveis

| # | Entregável | Requisito | Onde está | Situação |
| --- | --- | --- | --- | --- |
| 1 | Plano de Análise de Dados | RD01 | [`01-plano-analise.md`](01-plano-analise.md) | Revisado com as fontes validadas e os resultados da EDA (#58) |
| 2 | Plano de Preparação de Dados | RD02, RD03 | [`02-plano-preparacao.md`](02-plano-preparacao.md) + [`dados/pipeline/`](../../dados/pipeline/) | Pronto |
| 3 | Análise Exploratória (EDA) | RD04 | [`dados/notebooks/03-eda.ipynb`](../../dados/notebooks/03-eda.ipynb) | Pronto |
| 4 | Dashboard, versão inicial | RD05 | [`dados/dashboard/`](../../dados/dashboard/) | Pronto |
| 5 | Proposta de Integração e Publicação | RD06 | [`05-proposta-publicacao.md`](05-proposta-publicacao.md) | Proposta registrada. Publicação fora do escopo desta entrega (#64) |
| 6 | Dashboard consolidado | RD07 | [`dados/dashboard/`](../../dados/dashboard/) + [`06-decisoes-visuais.md`](06-decisoes-visuais.md) | Consolidado em execução local (#65) |
| 7 | Teste com o público-alvo e ajustes | RD08 | [Escopo da validação](#7-validação-com-usuários) | Fora do escopo desta entrega (#70, #71) |
| 8 | Storytelling e pitch | RD09 | [Roteiro e gráficos](08-storytelling/README.md) · [Pitch](https://github.com/Felipesmarq/MobiColab/issues/73) | Issues #72 e #73 encerradas |
| 9 | Documentação final | RD10 | este documento + [`docs/decisoes/`](../decisoes/README.md) | Este documento |
| Bônus | Modelagem preditiva | RD11 | [Notebook de previsão de lotação](../../dados/notebooks/10-modelagem.ipynb) | Experimento com dados simulados (#76) |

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

Na execução registrada na EDA, 23.696 relatos válidos entram na ouro. Ficam de fora 660 removidos pela moderação e 1.156 substituídos pelo próprio autor.

## 3. Visualizações

**Da EDA** ([notebook](../../dados/notebooks/03-eda.ipynb)):

| Visualização | Captura |
| --- | --- |
| H1 · Taxa de "lotado" por linha e hora | ![Mapa de calor linha × hora](imagens/h1-lotacao-linha-hora.png) |
| H2 · Falha do ar por linha, com IC de 95% | ![Ranking de falha do ar](imagens/h2-falha-do-ar-por-linha.png) |
| H3 · "Quente" por temperatura, com e sem ar | ![Quente com e sem ar](imagens/h3-quente-com-e-sem-ar.png) |
| H4 · Vaga PCD ocupada por nível de lotação | ![Vaga por lotação](imagens/h4-vaga-por-lotacao.png) |
| H4 · Vaga PCD por faixa horária, com a lotação | ![Vaga por faixa](imagens/h4-vaga-por-faixa.png) |
| Campos opcionais não informados e origem da temperatura | ![Campos ausentes e fontes de temperatura](imagens/eda-campos-nao-informados.png) |
| Distribuição de lotação, ar-condicionado, conforto térmico e vaga PCD | [Notebook, seção 2](../../dados/notebooks/03-eda.ipynb) |
| Volume por linha, hora e dia da semana | ![Volume](imagens/eda-volume.png) |
| H3 · Conforto térmico por temperatura, antes de separar pelo estado do ar | [Notebook, seção 3](../../dados/notebooks/03-eda.ipynb) |
| Agrupamento hierárquico e perfis de lotação ao longo do dia | ![Agrupamento](imagens/eda-agrupamento-linhas.png) |
| Outliers de volume por linha e hora | ![Outliers](imagens/eda-outliers-volume.png) |
| Combinações improváveis de lotação e fração de votos que são contestações | [Notebook, seção 4](../../dados/notebooks/03-eda.ipynb) |
| Séries diárias de relatos por usuário ativo, remoções e contestações | [Notebook, seção 4](../../dados/notebooks/03-eda.ipynb) |

**Do painel** (Streamlit; as decisões de cada gráfico estão em [`06-decisoes-visuais.md`](06-decisoes-visuais.md)):

| Aba | Indicadores e gráficos |
| --- | --- |
| Visão geral | [Indicadores do período e volume de relatos por dia](../../dados/dashboard/app.py#L172) |
| Lotação | [Indicadores de lotação e mapa de calor por linha e hora](../../dados/dashboard/app.py#L202) |
| Climatização | [Indicadores, ranking de falha com IC de 95% e taxa de “quente” por temperatura](../../dados/dashboard/app.py#L272) · [Captura](imagens/painel-climatizacao.jpg) |
| Acessibilidade | [Indicadores e ocupação da vaga por faixa horária e nível de lotação](../../dados/dashboard/app.py#L382) |
| Qualidade dos dados | [Indicadores e barras empilhadas por situação do relato](../../dados/dashboard/app.py#L493) · [Captura](imagens/painel-qualidade.jpg) |

Para ver os gráficos interativos, rode `docker compose up --build` e abra <http://localhost:8501>.

**Do storytelling:** [lotação no pico](08-storytelling/01-lotacao-no-pico.png), [calor sem ar-condicionado](08-storytelling/02-calor-sem-ar.png) e [vaga PCD por nível de lotação](08-storytelling/03-vaga-pcd-e-lotacao.png).

**Da modelagem:** matrizes de confusão e curvas ROC e precisão–recall para o baseline e a regressão logística. No teste temporal com 4.906 relatos simulados, a regressão atingiu F1 de 0,682 e ROC AUC de 0,721. [Notebook de modelagem, seção 3](../../dados/notebooks/10-modelagem.ipynb)

## 4. Principais insights

1. **A taxa de “quente” sobe mais rápido sem ar.** Entre os relatos simulados que informaram conforto e estado do ar, 60% relatam “quente” em veículos sem ar e 17% em veículos com ar funcionando. A taxa sobe 6,1 pontos percentuais por 1 °C externo sem ar e 0,9 com o ar funcionando.
2. **A vaga PCD aparece mais ocupada nos relatos de veículos lotados.** Entre quem informou a vaga, 16% a relataram ocupada em veículos vazios, 32% em moderados e 69% em lotados.
3. **A proporção de “lotado” é maior nos picos.** A taxa passa de 15% na madrugada e 27% entre picos para cerca de 64% nos picos das 6–8h e 17–19h. No pico, chega a 72% nos sentidos que passam por um Terminal Integrado e a 59% nos demais.
4. **A taxa de falha observada depende de quem informa o estado do ar.** Entre os relatos de veículos climatizados que informam o estado do ar, a proporção observada vai de 40% a 60% por linha. O gerador usa 25% de falha e aumenta a chance de preenchimento quando ela ocorre.

Como aplicação prática da análise, o storytelling propõe coletar relatos reais em linhas comparáveis, com e sem passagem por Terminal Integrado, dentro e fora do pico. [Recomendação à Prefeitura](08-storytelling/README.md#encerramento)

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

A validação desta entrega cobre a execução local do site e do painel, os testes automatizados do pipeline e a medição local do envio de relatos. O teste com passageiros e os ajustes derivados dele foram retirados do escopo. A facilidade de concluir tarefas continua a avaliar em um piloto com o público-alvo. [Proposta de validação](05-proposta-publicacao.md) · [Medição do envio](../desempenho-envio.md) · [Teste de uso](https://github.com/Felipesmarq/MobiColab/issues/70) · [Ajustes](https://github.com/Felipesmarq/MobiColab/issues/71)

## 8. Limitações e próximos passos

- **Dados mockados.** Os padrões foram programados; nenhum achado vale para passageiros reais até a coleta com usuários.
- **Falta não aleatória.** Ar, conforto e vaga PCD são opcionais, e quem informa tende a ter algo a reclamar. Taxas desses campos ficam superestimadas e sempre aparecem com o denominador.
- **Linhas da análise.** O mock usa as 5 linhas de desenvolvimento. O GTFS real está validado e importável, mas os relatos mockados não foram gerados sobre ele.
- **BRT.** O GTFS agrupa BRT e ônibus na mesma categoria. Identificar as linhas BRT requer uma lista complementar. [ADR 0029](../decisoes/0029-gtfs-oficial-do-grande-recife.md)
- **Usuários anômalos.** A ouro não tem identificador de usuário por privacidade. A detecção fica com a moderação, e uma tabela anônima de atividade é sugestão para depois (EDA, conclusão).

## 9. Como reproduzir

- **App, painel e dados de demonstração:** `docker compose up --build` (README, seção "Como rodar").
- **Análise registrada no notebook:** os passos estão na introdução do [notebook](../../dados/notebooks/03-eda.ipynb). São 28 dias terminando em 01/11/2026, com a temperatura do INMET convertida por `importar_inmet` antes do `gerar_mock` ([`dados/README.md`](../../dados/README.md)).
