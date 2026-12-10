# RD06 — Proposta de integração e publicação

O MobiColab terá dois acessos públicos. No site Django, passageiros podem buscar uma linha, consultar o status por sentido e entrar na conta para relatar as condições do veículo. No painel Streamlit, a equipe e a Prefeitura podem explorar padrões por linha, modal, período e faixa horária. O item **Painel** no site leva ao Streamlit, e o botão **Voltar para o MobiColab** retorna à busca.

Esta proposta define a publicação vinculada ao [issue #64](https://github.com/Felipesmarq/MobiColab/issues/64). A escolha de infraestrutura está no [ADR 0032](../decisoes/0032-hospedagem-do-site-e-do-painel.md).

## Estrutura do painel

| Aba | Pergunta | Visualização principal |
| --- | --- | --- |
| Visão geral | Como está o sistema no período escolhido? | Indicadores de relatos válidos e linhas com relato, com barras de volume por dia |
| Lotação | Em que linhas e horários é mais comum relatar lotação? | Mapa de calor da proporção de relatos de “lotado” por linha e hora |
| Climatização | Onde o ar falha e quando o calor pesa? | Ranking de falhas por linha e comparação dos relatos de “quente” por temperatura, com e sem ar |
| Acessibilidade | Quando a vaga PCD está ocupada? | Barras de ocupação por faixa horária e por nível de lotação |
| Qualidade dos dados | Quanto dos dados recebidos entra na análise? | Indicadores de contestações, remoções e substituições, com o volume por situação ao longo do tempo |

## Wireframes da equipe de Design

As telas abaixo foram exportadas do canvas do redesign. A [coleção de Design](../design/README.md#painel-de-dados-rf06-rd07) reúne a fonte, as versões HTML e as capturas das cinco abas, dos filtros e do estado sem dados.

| Tela | Organização |
| --- | --- |
| [Visão geral em desktop](../design/telas/PainelVisaoGeral.png) | Filtros na lateral. Na área principal, retorno ao site, título, abas, indicadores e gráfico |
| [Painel em celular](../design/telas/PainelMobile.png) | Navegação por abas acima dos indicadores e gráficos. As visualizações seguem em sequência vertical |
| [Filtros em celular](../design/telas/PainelMobileFiltros.png) | Modal, linha, período e faixa horária em um painel acionado pelo usuário |
| [Estado sem dados](../design/telas/PainelSemDados.png) | Mensagem para ajustar os filtros quando a seleção não contém relatos |

Em cada aba, a pergunta aparece antes dos indicadores e do gráfico principal. A legenda explicita o denominador das taxas e sinaliza quando há poucos relatos. A origem simulada deve ficar visível acima dos resultados da demonstração.

## Integração e ferramenta

O **Streamlit** reaproveita o pipeline em Python e permite combinar filtros, indicadores e gráficos Altair na mesma interface. O painel é público e usa os agregados da camada ouro. A autenticação e os relatos individuais ficam no Django.

```mermaid
flowchart LR
    Site["Site Django"] -->|Grava relatos| DB[("PostgreSQL")]
    Site <-->|Links de navegação| Painel["Painel Streamlit"]
    DB -->|Extrai relatos e fontes| Pipeline["Pipeline bronze → prata → ouro"]
    Pipeline -->|Grava agregados| DB
    DB -->|Leitura da camada ouro| Painel
```

A opção proposta é uma VM **Amazon EC2 na região São Paulo**, com Docker Compose para Django, Streamlit e PostgreSQL. Um proxy HTTPS entrega o site no domínio da equipe e o painel em um subdomínio. `SITE_URL` e `PAINEL_URL` apontam para esses endereços quando o domínio estiver disponível.

## O que verificar na publicação

- Preparar uma base de demonstração com o catálogo do GTFS oficial, uma amostra documentada de linhas com relatos simulados e a camada ouro preenchida.
- Abrir site e painel de fora do servidor e testar os links nos dois sentidos, o cadastro, o envio de relato e a consulta pública.
- Conferir as cinco abas, os filtros e o aviso de dados simulados. A implementação dos filtros na aba Qualidade dos dados faz parte da consolidação no [issue #65](https://github.com/Felipesmarq/MobiColab/issues/65).
- Executar o pipeline e conferir os novos totais no painel após renovar o cache. Registrar os endereços públicos e o procedimento de atualização no README.
