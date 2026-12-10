# 0032 — Hospedagem do site e do painel

- **Data:** 09/12/2026
- **Fase:** 2
- **Status:** proposta
- **Requisitos ligados:** RD06, RD07, RF06, RNF07

## Contexto

A apresentação e o teste de uso precisam de dois endereços acessíveis fora do ambiente de desenvolvimento. O site Django e o painel Streamlit já compartilham o PostgreSQL no Docker Compose. A publicação também precisa acomodar a importação do GTFS oficial, que usa cerca de 2 GB de memória durante o processamento ([ADR 0029](0029-gtfs-oficial-do-grande-recife.md)).

## Decisão

A hospedagem proposta para a entrega é **uma VM Amazon EC2 em São Paulo (`sa-east-1`)**, com Linux x86-64, 4 GiB de memória como ponto de partida e armazenamento persistente em EBS para o PostgreSQL. Site, painel e banco rodam como serviços do mesmo projeto Compose.

Um proxy reverso com TLS encaminha o domínio principal ao Django e um subdomínio ao Streamlit. O proxy também encaminha a conexão WebSocket do painel. A configuração de publicação usará um servidor WSGI para o Django, servirá os arquivos estáticos coletados, rodará com `DEBUG=False` e manterá o banco na rede interna. A conta do painel terá permissão de leitura na camada ouro, inclusive nas tabelas recriadas pelo pipeline.

## Alternativas consideradas

- **Serviços gerenciados separados para Django, Streamlit e PostgreSQL.** Reduzem a administração do servidor, com configuração de rede e publicação distribuída entre os três serviços.
- **VM única com Compose.** Reaproveita o arranjo local e mantém o pipeline perto do banco. A equipe assume a configuração do proxy e a operação da VM.

## Consequências

- A VM, o volume e o domínio dependem de uma conta e de orçamento autorizados pela equipe. O domínio será definido no [issue #64](https://github.com/Felipesmarq/MobiColab/issues/64), que executa a publicação.
- A configuração de produção precisa prever reinício dos serviços, atualização da camada ouro e backup do banco antes de mudanças de versão.
- O ambiente inicial serve à demonstração e ao teste de uso com dados simulados identificados. Os endereços públicos serão registrados no README após a verificação da publicação.
