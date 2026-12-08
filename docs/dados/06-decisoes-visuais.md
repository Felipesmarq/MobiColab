# RD07 — Decisões visuais do painel

> **Status: versão da equipe de CC, a revisar com o Design.** O checklist da seção 3 precisa da revisão da equipe de Design antes da entrega. O painel está em `dados/dashboard/` e roda com `docker compose up --build` (ver o README). Requisito: RD07 em [`docs/spec.md`](../spec.md).

O painel responde a uma pergunta por aba e lê só a camada ouro do pipeline (RD03). Os números abaixo vêm dos 28 dias de dados mockados usados na EDA, de 05/10 a 01/11/2026, com a temperatura real do INMET. **São dados mockados:** mostram que o painel recupera os padrões programados no gerador, não o comportamento dos passageiros.

## 1. Regras que valem para todos os gráficos

| Regra | Por quê |
| --- | --- |
| O título de cada aba é a pergunta que ela responde | O leitor sabe o que procurar antes de olhar o gráfico (narrativa visual, RD05) |
| Taxas saem da soma das contagens do filtro, nunca de média de taxas | Uma hora com 2 relatos não pode pesar como uma com 90 |
| Taxa sem denominador fica vazia, não zero | "Ninguém informou" é diferente de "ninguém viu o problema" |
| Um azul de destaque (`#1e3a8a`, o mesmo do site) para o que o gráfico quer mostrar; cinza para o resto | Cor só onde há o que destacar (pré-atenção) |
| Vermelho só para lotação (mapa de calor) e para relatos removidos | Vermelho lê como alerta; usado só onde é alerta |
| Porcentagens com eixo de 0% a 100% | Barras e linhas sem eixo cortado não exageram diferenças |
| Uma legenda curta abaixo de cada gráfico diz como ler e qual o cuidado | O painel é público; quem abre não conhece o pipeline |
| Aviso de **DADOS MOCKADOS** no topo sempre que os dados exibidos são mockados | Regra do RD02 |
| Filtros na barra lateral (modal, linha, período, faixa horária) valem para todas as abas | Critério do RD05 e do RF06 |

## 2. Cada visualização

| Aba | Pergunta | Gráfico | Por que esse tipo | Cor | O que mostra (mock) |
| --- | --- | --- | --- | --- | --- |
| Visão geral | Como está o sistema no período escolhido? | 4 indicadores e barras de relatos por dia | Números grandes dão a ordem de grandeza; barras por dia mostram o ritmo da semana | Azul de destaque | 23.696 relatos válidos, 46% de "lotado"; fim de semana com metade do volume |
| Lotação | Em que linhas e horários a lotação é pior? (H1) | Mapa de calor linha × hora | Duas dimensões categóricas e uma taxa: o padrão aparece como faixas, sem ler número por número | Escala de vermelhos de 0% a 100% | Picos às 6–8h e 17–19h em todas as linhas; 1076 e SUL, que passam por Terminal Integrado, ficam mais escuras (72% × 59% de "lotado" no pico) |
| Climatização | Onde o ar falha? (H2) | Barras horizontais ordenadas, com intervalo de confiança de 95% | Ranking pede barras ordenadas; o intervalo impede comparar linhas que na verdade empatam | Azul; intervalo em preto | Falha de 40% (061) a 60% (018); a legenda avisa que a taxa observada superestima a real (MNAR) |
| Climatização | Quando o calor pesa? (H3) | Linhas da taxa de "quente" por grau de temperatura, uma sem ar e outra com ar funcionando | Duas séries contra uma variável contínua; a distância entre as linhas é o achado | Sem ar em azul (o achado); ar funcionando em cinza | Sem ar, o "quente" vai de 21% a 81% entre 22 °C e 32 °C; com o ar funcionando, fica perto de 17% |
| Acessibilidade | Quando a vaga PCD está ocupada? (H4) | Barras por faixa horária, com a linha tracejada da taxa de "lotado" | Faixas em ordem do dia; a linha mostra que vaga e lotação andam juntas | Azul; linha em preto | De 18% na madrugada a 54–56% nos picos |
| Acessibilidade | (mesma pergunta, relato a relato) | Barras de vaga ocupada por nível de lotação | Três categorias ordenadas; a escada é o achado | Um azul em três intensidades (vazio → lotado) | Vaga ocupada em 16% dos relatos de veículo vazio, 32% de moderado e 69% de lotado (V de Cramér = 0,44) |
| Qualidade dos dados | Dá para confiar nos números? | 4 indicadores e barras empilhadas por dia (válidos, substituídos, removidos) | Partes de um todo por dia; mostra quanto fica fora da análise e por quê | Válidos em cinza; substituídos em laranja claro; removidos em vermelho | 3% removidos pela moderação, 5% substituídos pelo autor, 23% dos votos contestam |

## 3. Checklist de design

Preenchido pela equipe de CC; a coluna "Design" é da revisão com a equipe de Design.

| Critério | Situação | Design |
| --- | --- | --- |
| **Clareza:** cada gráfico responde à pergunta do título sem precisar de explicação oral | Sim, com legenda de leitura abaixo de cada um | A revisar |
| **Contraste:** texto e marcas legíveis no tema claro (WCAG AA) | Azul `#1e3a8a` sobre branco tem contraste 10,4:1; o cinza `#94a3b8` só é usado em marcas, não em texto | A revisar |
| **Hierarquia visual:** pergunta → gráfico → legenda; o achado em destaque | Sim; um destaque por gráfico | A revisar |
| **Usabilidade:** filtros visíveis e que afetam tudo; funciona em tela estreita | Filtros na barra lateral; rótulos encurtados para não cortar; dica de mouse com os números | A revisar (testar em 360 px) |
| **Coerência com o site:** mesma cor, botão de voltar ao site | Sim; "Painel" no menu do site e "Voltar para o MobiColab" no painel | A revisar com a linha visual (#69) |

## 4. Insights até aqui

1. **A lotação tem hora e lugar:** os picos da manhã e da tarde, e mais forte nas linhas que passam por Terminal Integrado (H1).
2. **Sem ar, o calor de fora entra no ônibus:** a taxa de "quente" sobe cerca de 6 pontos percentuais por grau nos veículos sem ar, contra menos de 1 ponto com o ar funcionando (H3). Com 84% da frota sem ar (RD01), esse é o argumento mais forte para a Prefeitura.
3. **Lotação tira a vaga PCD de quem precisa:** a vaga está ocupada em 69% dos relatos de veículo lotado, contra 16% nos vazios (H4).
4. **A falha do ar varia entre linhas,** mas a taxa observada é superestimada por quem escolhe relatar (H2); o painel diz isso na legenda.

Todos esses achados vêm de dados mockados com os padrões programados. A versão com usuários reais segue o mesmo painel, com o filtro `origem = 'real'`.

## 5. O que falta

- Revisão do Design (seção 3) e aplicação da linha visual (#69).
- Publicação com link público (#64) e o teste de uso (#70), cujos achados voltam para este documento.
