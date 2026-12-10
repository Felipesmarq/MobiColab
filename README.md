# MobiColab

Passageiros do transporte público do Recife reportam, em poucos toques, a lotação, a climatização e a acessibilidade do veículo em que estão — e outros passageiros consultam esses relatos para decidir se embarcam ou esperam o próximo.

- **Spec (fonte da verdade):** [`docs/spec.md`](docs/spec.md)
- **Decisões e seus porquês:** [`docs/decisoes/`](docs/decisoes/README.md)
- **Trilha de dados:** [`docs/dados/`](docs/dados/)
- **Documentação final de AVD** — [fontes, visualizações, hipóteses e decisões](docs/dados/09-documentacao-final.md)
- **Plano de publicação:** [proposta de integração do site com o painel](docs/dados/05-proposta-publicacao.md)

## Onde fica cada coisa

| Pasta | O que tem | Quem mexe |
| --- | --- | --- |
| [`src/`](src/) | Aplicação Django: `config`, `contas`, `transporte`, `relatos`, `templates` | Backend |
| [`tests/`](tests/) | Testes automatizados (um arquivo por RF) | Backend |
| `dados/` | Mock, pipeline, notebooks e dashboard Streamlit (a partir da fase 1) | Dados (CC) |
| [`docs/`](docs/) | Spec, documentos de dados (RD) e decisões (ADR) | Todos |
| [`docker/`](docker/) | Dockerfile e entrypoint | Backend |

Os arquivos soltos na raiz (`manage.py`, `compose.yaml`, `pyproject.toml`, `uv.lock`, `.env.example`) ficam ali porque as ferramentas os procuram na raiz. Detalhes em [ADR 0024](docs/decisoes/0024-organizacao-do-repositorio.md).

## Como rodar

Pré-requisito: [Docker](https://docs.docker.com/engine/install/) com o plugin Compose. Um comando sobe tudo:

```bash
docker compose up --build
```

Na primeira vez leva cerca de dois minutos: o Compose sobe o banco, aplica as migrations, carrega as linhas de desenvolvimento, gera 28 dias de dados mockados até hoje e roda o pipeline. Depois disso, subir de novo é rápido (só a camada ouro é atualizada).

| O quê | Endereço |
| --- | --- |
| Site | <http://localhost:8000> |
| Admin (moderação na fila de revisão de Relatos) | <http://localhost:8000/admin/> |
| Painel de dados (também pelo item "Painel" do menu) | <http://localhost:8501> |

Para entrar no Admin, crie um usuário em outro terminal:

```bash
docker compose exec web python manage.py createsuperuser
```

Gerar de novo os dados mockados até hoje: `docker compose exec web python manage.py preparar_demo --forcar`. Para subir sem os dados de demonstração: `PREPARAR_DEMO=0 docker compose up`.

### Atalhos com `make` (opcional)

Quem tiver o `make` (no Ubuntu: `sudo apt install make`) pode usar os atalhos do `Makefile`. `make` sozinho lista todos:

| Comando | O que faz |
| --- | --- |
| `make up` | Sobe tudo no Docker em segundo plano, com os dados de demonstração |
| `make admin` | Cria um usuário administrador |
| `make dados` | Gera de novo os dados mockados até hoje |
| `make logs` / `make down` | Acompanha os logs / para tudo |
| `make dev` | Sobe site e painel **sem Docker**, com SQLite local (precisa do [uv](https://docs.astral.sh/uv/)) |

### Importar as linhas reais (GTFS do Grande Recife)

O GTFS oficial é validado no [ADR 0029](docs/decisoes/0029-gtfs-oficial-do-grande-recife.md). Baixe `https://www.granderecife.pe.gov.br/gtfs/gtfs.zip` para `dados/externos/gtfs/grande-recife.zip` e rode:

```bash
docker compose exec web python manage.py importar_gtfs dados/externos/gtfs/grande-recife.zip
```

Os dados mockados continuam nas 5 linhas de desenvolvimento.

### Sem Docker

Com [uv](https://docs.astral.sh/uv/) instalado, `make dev` faz tudo com um banco SQLite em `dados/externos/` (fora do git). Sem o `make`, os passos são os do alvo `dev` no `Makefile`.

## Estilos (Tailwind)

O CSS vem do Tailwind CLI standalone, sem Node ([ADR 0027](docs/decisoes/0027-tailwind-cli-standalone-e-htmx.md)). O arquivo gerado, `src/static/css/tailwind.css`, **fica versionado**: rodar o app e os testes não exige nada além do `uv sync`.

Só precisa regenerar quem mexer em classes dos templates (em `src/templates/`) ou em `tailwind/entrada.css`:

```bash
python scripts/tailwind.py           # gera o CSS uma vez
python scripts/tailwind.py --watch   # regenera ao salvar
```

Na primeira execução o script baixa o binário para `.tools/` (ignorado pelo git). Depois de regenerar, **commite o `tailwind.css`**; esquecer isso deixa a página sem o estilo novo.

## Testes e qualidade

```bash
docker compose exec web pytest
uv run ruff check . && uv run ruff format --check .
```

## Como contribuir

1. Pegue uma issue no quadro do projeto. Toda issue cita o requisito da spec (RF, RN, RNF ou RD).
2. Crie uma branch curta a partir da `main` (ex.: `rf03-envio-relato`).
3. Escreva o teste do critério de aceite antes do código.
4. Abra um PR em português, com `Closes #N` na descrição (a palavra-chave precisa ser em inglês — `Fecha #N` não funciona). Assim a issue fecha sozinha no merge e o card vai para Feito. O CI precisa estar verde e um colega precisa aprovar.
5. Se o código precisar de algo que a spec não diz, atualize a spec no mesmo PR. Se tomar uma decisão relevante, registre um ADR em `docs/decisoes/`.

## Licença

[MIT](LICENSE)
