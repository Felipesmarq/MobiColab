# RD01 — Plano de Análise de Dados

> **Versão revisada em 09/12/2026** com as fontes validadas no [RD02](02-plano-preparacao.md) e os resultados da [EDA](../../dados/notebooks/03-eda.ipynb). Entregável 1 da trilha de Análise e Visualização de Dados ([RD01](../spec.md#rd01--plano-de-análise-de-dados)).

## 1. Problema

Quem usa ônibus, BRT e metrô na Região Metropolitana do Recife não tem informação sobre as condições do próximo veículo — se está lotado, se o ar-condicionado funciona, se a vaga PCD está livre. A espera é às cegas, e o desconforto no calor do Recife empurra as pessoas para o carro e para o transporte por aplicativo.

O desconforto é estrutural: segundo o Grande Recife, dos 2.462 ônibus em circulação no início de 2026, só 401 (cerca de 16%) tinham ar-condicionado ([Diário de Pernambuco](https://www.diariodepernambuco.com.br/amp/vida-urbana/2026/01/11705131-aumento-da-passagem-passageiros-devem-pagar-mais-caro-para-usar-onibus-velhos-e-sem-ar-condicionado.html)).

**Objetivo da análise:** mostrar **onde e quando** o desconforto pesa mais — lotação, calor, ar quebrado e vaga PCD ocupada — para que a Prefeitura do Recife tenha evidência para priorizar linhas e horários.

## 2. Perguntas e hipóteses

O quadro preserva as hipóteses e as visualizações propostas antes da EDA. As fontes foram atualizadas com a validação do RD02. A seção 4 registra os ajustes feitos depois da análise.

| Pergunta | Hipótese | Variáveis | Fonte | Visualização inicial |
| --- | --- | --- | --- | --- |
| **Q1.** Em que linhas e horários a lotação é pior? | **H1.** A lotação se concentra nos picos da manhã e da tarde, nas linhas que chegam aos Terminais Integrados (TIs). | `Relato.lotacao`, `Relato.criado_em` (faixa horária, dia da semana), `Relato.linha`, `Relato.sentido`, `Parada.eh_terminal` via `LinhaParada` | Relatos simulados e itinerários das cinco linhas de desenvolvimento na EDA. GTFS oficial para o catálogo de linhas e terminais | Mapa de calor linha × hora |
| **Q2.** Com que frequência o ar falha em veículos climatizados? | **H2.** A taxa de "não funcionando" varia entre linhas e operadoras. | `Relato.ar_condicionado`, `Relato.linha`, `Linha.operadora` | Relatos simulados para a comparação por linha. GTFS oficial para a dimensão de operadora na análise futura | Barras ranqueadas por linha e por operadora |
| **Q3.** O desconforto térmico acompanha a temperatura externa? | **H3.** A proporção de relatos "quente" cresce com a temperatura, com associação mais forte em veículos sem ar. | `Relato.conforto_termico`, `Relato.ar_condicionado`, `Relato.criado_em` e temperatura horária | Relatos simulados e temperatura externa do INMET A301, com temperatura sintética para as horas da amostra além da série medida | Dispersão com linha de tendência, separada por "com ar" e "sem ar" |
| **Q4.** Quando a vaga PCD está ocupada? | **H4.** A ocupação da vaga PCD acompanha a lotação. | `Relato.vaga_pcd`, `Relato.lotacao`, faixa horária | Relatos (mock) | Barras empilhadas por faixa horária |

### Método de análise

- **H1.** Comparar a proporção de relatos "lotado" entre faixas horárias e conforme a passagem por TI no sentido relatado. Medir as associações com V de Cramér.
- **H2.** Dividir o número de relatos de ar "não funcionando" pela soma de "funcionando" e "não funcionando". Estimar o intervalo de confiança de 95% para cada linha no ranking, com mínimo de 30 relatos nesse denominador. A comparação por operadora depende de relatos vinculados às linhas do GTFS.
- **H3.** Medir a correlação de Spearman entre a temperatura externa e a proporção de "quente" por hora. Para comparar "sem ar" e "ar funcionando", agregar a taxa por grau de temperatura em cada grupo.
- **H4.** Calcular a proporção de "vaga ocupada" por nível de lotação e por faixa horária, entre relatos que informaram a vaga. Medir a associação entre `vaga_pcd` e `lotacao` com V de Cramér.

## 3. Fontes candidatas e situação

O [plano de preparação](02-plano-preparacao.md#1-fontes) registra a validação, a cobertura e o tratamento de cada fonte.

| Fonte | Conteúdo | Formato | Uso | Situação |
| --- | --- | --- | --- | --- |
| [Dados mockados](../../dados/mock/) | Relatos com o mesmo esquema do app | Gerador e `config.yaml` | H1–H4 no MVP | Validados pelos testes do gerador. A execução registrada na EDA cobre 05/10 a 01/11/2026 |
| [Linhas e paradas de desenvolvimento](../../src/transporte/fixtures/linhas_dev.json) | Cinco linhas e seus itinerários | JSON | Linha, sentido e terminal na EDA | Base de desenvolvimento usada nos relatos simulados da EDA. A cobertura de operadoras é parcial |
| [GTFS oficial do Grande Recife](../decisoes/0029-gtfs-oficial-do-grande-recife.md) | Linhas, operadoras, paradas e itinerários | GTFS (ZIP) | Dimensões de linha, operadora e terminal | Validado no RD02. O catálogo oficial pode ser importado pelo app |
| INMET, estação A301 (Recife) | Temperatura externa horária | CSV | H3 e calibração do mock | Série validada no RD02, com medições de 21/05 a 31/10/2026. Na EDA, cobre 605 das 630 horas com relato |
| Frota climatizada por linha | Se a linha opera com ar | A pedir à Prefeitura | H2, H3 e calibração do mock | Não solicitado |
| Relatos de usuários reais | Lotação, clima, ar e vaga PCD por linha e hora | PostgreSQL | Repetir H1–H4 com dados reais | Depois do lançamento |

## 4. O que a EDA mudou no plano

Na execução registrada no [notebook](../../dados/notebooks/03-eda.ipynb), os relatos são simulados. As quatro hipóteses ainda precisam ser verificadas com relatos de passageiros.

| Hipótese | Resultado na amostra simulada | Visualização escolhida |
| --- | --- | --- |
| H1 | Nos picos, os relatos de "lotado" chegaram a 72% nos sentidos que passam por TI e a 59% nos demais. | Mapa de calor por linha e hora. Sinalizar células com poucos relatos |
| H2 | A proporção observada de falhas variou entre linhas. A comparação por operadora ficou inconclusiva com a cobertura parcial da base de desenvolvimento. | Ranking por linha com intervalo de confiança de 95%, denominador e aviso sobre viés de preenchimento |
| H3 | A taxa de "quente" subiu 6,1 pontos percentuais por °C no grupo sem ar e 0,9 ponto no grupo com ar funcionando. | Comparar as duas séries por grau de temperatura externa. A dispersão por hora permanece na EDA como análise geral |
| H4 | A vaga apareceu como ocupada em 16% dos relatos de veículos vazios, 32% dos moderados e 69% dos lotados, entre quem informou a vaga. | Barras por nível de lotação e comparação por faixa horária, com denominadores visíveis |

## 5. Limitações conhecidas

- **Relatos simulados.** Os achados mostram se o pipeline e as visualizações recuperam os padrões programados no gerador. Toda análise de dados simulados identifica a origem da amostra.
- **Campos opcionais com viés.** Ar, conforto e vaga PCD são opcionais. Na simulação, pessoas relatam o estado do ar com maior frequência quando ele está quebrado, então a taxa observada de falha fica acima da taxa programada. Com relatos reais, a falta não aleatória (MNAR) é uma hipótese a investigar.
- **Dados de linhas e clima.** O GTFS oficial identifica as operadoras, agrupa ônibus e BRT no mesmo tipo e usa apenas códigos como nome para a maior parte das paradas. A variável do INMET mede a temperatura **externa**, enquanto o passageiro relata a sensação térmica dentro do veículo.

## 6. Próximos passos

1. Conferir os recortes, denominadores e avisos de origem no [dashboard consolidado](06-decisoes-visuais.md).
2. Repetir H1–H4 com relatos do piloto, no recorte `origem = 'real'`, e avaliar H2 por operadora usando linhas vinculadas ao GTFS e amostras suficientes.
