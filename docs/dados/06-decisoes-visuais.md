# RD07 — Decisões visuais do painel

> **Status: painel consolidado para demonstração local.** O [guia de execução](../../README.md#como-rodar) sobe o site e o painel. O requisito de dados é o [RD07](../spec.md#rd07--dashboard-consolidado).

O painel responde a uma pergunta por aba e lê só a camada ouro do pipeline (RD03). Os números abaixo vêm dos 28 dias de dados mockados usados na EDA, de 05/10 a 01/11/2026, com a temperatura real do INMET. **São dados mockados:** mostram que o painel recupera os padrões programados no gerador, não o comportamento dos passageiros.

## 1. Regras que valem para todos os gráficos

| Regra | Por quê |
| --- | --- |
| O título de cada aba é a pergunta que ela responde | O leitor sabe o que procurar antes de olhar o gráfico (narrativa visual, RD05) |
| Taxas saem da soma das contagens do filtro, nunca de média de taxas | Uma hora com 2 relatos não pode pesar como uma com 90 |
| Taxa sem denominador fica vazia, não zero | "Ninguém informou" é diferente de "ninguém viu o problema" |
| Verde de destaque (`#1d6434`, o mesmo do site), com bege e marrom nos recortes e escalas | Cor só onde há o que destacar (pré-atenção) |
| Vermelho para relatos removidos | Vermelho lê como alerta; usado só onde é alerta |
| Porcentagens com eixo de 0% a 100% | Barras e linhas sem eixo cortado não exageram diferenças |
| Uma legenda curta abaixo de cada gráfico diz como ler e qual o cuidado | O leitor consegue interpretar o gráfico sem conhecer o pipeline |
| Seletor de origem com identificação no topo do painel | Mantém os relatos reais e simulados em recortes distintos |
| Filtros na barra lateral (origem, modal, linha, período e faixa horária) valem para todas as abas | Critério do RD05 e do RF06 |

## 2. Cada visualização

| Aba | Pergunta | Gráfico | Por que esse tipo | Cor | O que mostra (mock) |
| --- | --- | --- | --- | --- | --- |
| Visão geral | Como está o sistema no período escolhido? | 4 indicadores e barras de relatos por dia | Números grandes dão a ordem de grandeza; barras por dia mostram o ritmo da semana | Verde de destaque | 23.696 relatos válidos, 46% de "lotado"; fim de semana com metade do volume |
| Lotação | Em que linhas e horários a lotação é pior? (H1) | Mapa de calor linha × hora | Duas dimensões categóricas e uma taxa: o padrão aparece como faixas, sem ler número por número | Escala de bege a marrom, de 0% a 100% | Picos às 6–8h e 17–19h em todas as linhas; 1076 e SUL, que passam por Terminal Integrado, ficam mais escuras (72% × 59% de "lotado" no pico) |
| Climatização | Onde o ar falha? (H2) | Barras horizontais ordenadas, com intervalo de confiança de 95% | Ranking pede barras ordenadas; o intervalo impede comparar linhas que na verdade empatam | Verde, com intervalo em preto | Falha de 40% (061) a 60% (018); a legenda avisa que a taxa observada superestima a real (MNAR) |
| Climatização | Quando o calor pesa? (H3) | Linhas da taxa de "quente" por grau de temperatura, uma sem ar e outra com ar funcionando | Duas séries contra uma variável contínua; a distância entre as linhas é o achado | Sem ar em verde e ar funcionando em marrom médio | Sem ar, o "quente" vai de 21% a 81% entre 22 °C e 32 °C; com o ar funcionando, fica perto de 17% |
| Acessibilidade | Quando a vaga PCD está ocupada? (H4) | Barras por faixa horária, com a linha tracejada da taxa de "lotado" | Faixas em ordem do dia; a linha mostra que vaga e lotação andam juntas | Verde, com linha em preto | De 18% na madrugada a 54–56% nos picos |
| Acessibilidade | (mesma pergunta, relato a relato) | Barras de vaga ocupada por nível de lotação | Três categorias ordenadas; a escada é o achado | Verde em três intensidades (vazio → lotado) | Vaga ocupada em 16% dos relatos de veículo vazio, 32% de moderado e 69% de lotado (V de Cramér = 0,44) |
| Qualidade dos dados | Dá para confiar nos números? | 4 indicadores e barras empilhadas por dia (válidos, substituídos, removidos, fora do padrão) | Partes de um todo por dia; mostra quanto fica fora da análise e por quê | Válidos em verde, substituídos em bege escuro, removidos em vermelho e fora do padrão em marrom | 3% removidos pela moderação, 5% substituídos pelo autor, 23% dos votos contestam |

## 3. Checklist de design

| Critério | Verificação local |
| --- | --- |
| **Clareza** | Cada aba traz a pergunta principal e uma legenda de leitura. O cartão de desconforto térmico distingue veículos sem ar de veículos com falha do equipamento. |
| **Contraste** | O verde sobre branco tem contraste de 7,2:1 e o marrom sobre o bege tem 8,1:1. Percentuais e contagens complementam as cores dos gráficos. |
| **Hierarquia** | Pergunta, indicadores, gráfico e legenda seguem essa ordem. O destaque visual usa a paleta do site. |
| **Usabilidade** | A origem aparece acima das abas. Os filtros são compartilhados, a qualidade inclui relatos excluídos e o botão **Atualizar dados** carrega o resultado do pipeline. A aba Qualidade foi conferida a 360 px. |
| **Coerência com o site** | O menu **Painel** abre o Streamlit e o botão **Voltar para o MobiColab** retorna ao Django. |

## 4. Insights até aqui

1. **A lotação tem hora e lugar:** os picos da manhã e da tarde, e mais forte nas linhas que passam por Terminal Integrado (H1).
2. **Sem ar, o calor de fora entra no ônibus:** a taxa de "quente" sobe cerca de 6 pontos percentuais por grau nos veículos sem ar, contra menos de 1 ponto com o ar funcionando (H3). Com 84% da frota sem ar (RD01), esse é o argumento mais forte para a Prefeitura.
3. **Lotação tira a vaga PCD de quem precisa:** a vaga está ocupada em 69% dos relatos de veículo lotado, contra 16% nos vazios (H4).
4. **A falha do ar varia entre linhas,** mas a taxa observada é superestimada por quem escolhe relatar (H2); o painel diz isso na legenda.

Todos esses achados vêm de dados mockados com os padrões programados. A versão com usuários reais segue o mesmo painel, com o filtro `origem = 'real'`.

## 5. Integração e atualização dos dados

As análises leem `ouro.relatos_por_hora`. A aba Qualidade lê `ouro.qualidade_por_faixa`, que preserva modalidade, linha, período, faixa horária e origem também para relatos excluídos das análises. O gráfico atribui cada relato a uma situação. A remoção tem prioridade sobre a substituição, que tem prioridade sobre um valor fora do padrão. A tabela `ouro.qualidade_diaria` segue disponível para reproduzir a EDA.

Quando há relatos reais e simulados, o painel abre pelos reais. Trocar a origem aplica outro recorte a todas as abas. Relatos simulados aparecem com o aviso **DADOS MOCKADOS**. Horários e temperaturas mantêm as regras de preparação do RD02 e RD03.

Para atualizar uma base existente, execute `python manage.py pipeline` no ambiente local e clique em **Atualizar dados** no painel. A validação com pessoas fica para o [#70](https://github.com/Felipesmarq/MobiColab/issues/70). A demonstração desta entrega usa execução local.
