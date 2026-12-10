# RD09 — O que vale medir antes do próximo embarque

## Abertura

Quem espera no ponto decide se embarca sabendo pouco sobre a lotação, o calor e a disponibilidade da vaga PCD. No MobiColab, quem está a bordo registra essas condições por linha e sentido. O painel histórico reúne os relatos para mostrar quando e onde vale investigar.

A demonstração usa **23.696 relatos válidos simulados**, em cinco linhas de desenvolvimento, de 05/10 a 01/11/2026. A temperatura externa combina medições do INMET A301 e valores simulados, conforme a cobertura do período. Os gráficos mostram padrões que o gerador foi programado para produzir. A aplicação do método aos passageiros do Recife depende de coleta real. [EDA, seções 1 e 3](../../../dados/notebooks/03-eda.ipynb) · [Preparação das fontes](../02-plano-preparacao.md)

## 1. Nos picos, cerca de 64% dos relatos dizem “lotado”

![Gráfico H1. A proporção de relatos lotados sobe de 15% na madrugada e 27% entre picos para cerca de 64% nos picos da manhã e da tarde.](01-lotacao-no-pico.png)

Comece pela pergunta de quem está no ponto. Na simulação, os horários das 6h às 8h e das 17h às 19h concentraram a maior proporção de relatos de lotação. Nos picos, a proporção chegou a 72% nos sentidos que passam por um Terminal Integrado e a 59% nos demais. O gráfico usa o total de relatos válidos da faixa como denominador. [EDA, H1](../../../dados/notebooks/03-eda.ipynb)

## 2. A taxa de “quente” sobe mais sem ar-condicionado

![Gráfico H3. Para cada grau adicional de temperatura externa, a taxa de relatos de quente sobe 0,9 ponto percentual com ar funcionando e 6,1 pontos percentuais sem ar-condicionado.](02-calor-sem-ar.png)

Passe da lotação ao conforto. Na simulação, a inclinação da taxa de “quente” foi de 6,1 pontos percentuais por grau externo nos veículos sem ar e de 0,9 ponto nos veículos com ar funcionando. O cálculo usa relatos que informaram tanto o conforto quanto o estado do ar e faixas de temperatura com amostras suficientes. O gráfico apresenta uma associação simulada. [EDA, H3](../../../dados/notebooks/03-eda.ipynb)

## 3. Nos lotados, 69% relatam vaga PCD ocupada

![Gráfico H4. Entre os relatos com vaga PCD informada, a ocupação da vaga aparece em 16% nos veículos vazios, 32% nos moderados e 69% nos lotados.](03-vaga-pcd-e-lotacao.png)

Feche os achados com a decisão de embarque de quem precisa da vaga. Entre os relatos que informaram a vaga, ela apareceu ocupada em 16% dos veículos vazios, 32% dos moderados e 69% dos lotados. Esse percentual mede a ocupação informada, dentro da amostra simulada. [EDA, H4](../../../dados/notebooks/03-eda.ipynb)

## Encerramento

Proponha à Prefeitura um piloto com linhas que passam por um Terminal Integrado e linhas comparáveis, em horários de pico e fora de pico. Registre o volume de relatos e a proporção de campos preenchidos em cada recorte. Use a coleta para verificar a lotação, o conforto e a ocupação da vaga PCD antes de recomendar mudanças na operação.

## Decisões de storytelling

- Use esta sequência no pitch. A situação de embarque apresenta o problema, a lotação mostra quando ele pesa, o conforto acrescenta uma dimensão e a vaga PCD mostra a consequência para a acessibilidade.
- O verde destaca uma única barra por peça. As barras de comparação são cinza e os valores ficam junto às marcas. Os grupos compartilham alinhamento, escala e forma dentro de cada gráfico.
- O ranking de falha do ar (H2) fica como material de apoio. O preenchimento seletivo afeta a taxa, e a amostra disponível não sustentou uma comparação entre operadoras.
