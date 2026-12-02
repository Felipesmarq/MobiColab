# 0030 — Cache do status com o cache do Django, sem Redis no MVP

- **Data:** 02/12/2026
- **Fase:** 2
- **Status:** aceita
- **Requisitos ligados:** RF04, RN02, RN04, RNF02

## Contexto

A fase 2 previa cachear o status da linha (RF04) em Redis, para a tela de status não recalcular o peso de todos os relatos a cada acesso. Faltando uma semana para a entrega, um Redis a mais é uma peça a mais para subir no Compose e na publicação.

O status muda por dois motivos:
- algo acontece na linha: chega um relato, um voto ou uma remoção;
- o tempo passa: o peso decai (RN02) e relatos saem da janela de validade (RN04).

## Decisão

- **Cache do Django.** `regras.status_linha_em_cache` guarda o status de cada linha e sentido no cache do Django por `STATUS_CACHE_SEGUNDOS` (padrão 30 s). A tela de status e a API passam a usá-lo.
- **Invalidação.** Relato novo, voto e remoção apagam o cache daquela linha e sentido, depois do commit. O prazo curto cobre o que muda só com o tempo.
- **Backend configurável.** O padrão é a memória do processo (`locmemcache://`). Trocar por Redis é só configurar `CACHE_URL=redis://…`, sem mudar código.

## Alternativas consideradas

- **Redis desde já:** descartada para o MVP. É mais um serviço para publicar e manter, e o volume esperado não precisa dele.
- **Sem cache:** descartada. O cálculo percorre os relatos e os votos da janela a cada acesso; com o piloto, a tela de status é a mais acessada.

## Consequências

- **Vários processos:** com mais de um processo do servidor, cada um tem o próprio cache, e a invalidação só limpa o processo que recebeu a mudança. Os outros podem mostrar um status até 30 s mais velho. Isso é aceitável para o MVP e resolvido com `CACHE_URL` apontando para Redis.
- **"Atualizado há N min":** pode ficar até 30 s atrasado.
- **Testes:** o cache é limpo antes de cada teste (`tests/conftest.py`).
