# Telas do redesign (exportadas do canvas)

Cópia local das telas do canvas de design “MobiColab — redesign”, para quem não tem acesso ao canvas (inclusive o Claude Code). As regras (tokens, componentes, estados, acessibilidade) estão em [`../design.md`](../design.md); este diretório é a referência visual.

## O que tem aqui

| Pasta | Conteúdo | Para que serve |
| --- | --- | --- |
| `telas/*.png` | Imagem de cada tela no tamanho de referência | Ver como a tela deve ficar |
| `telas/*.html` | HTML estático já renderizado, com estilos inline | Medidas, cores, textos e estrutura exatos; abre no navegador |
| `fonte/*.dc.html` | Fonte original do canvas, com a lógica dos estados | Ver o que muda entre estados (props, condições, cliques) |
| `fontes/` | Geist e Geist Mono (OFL, ver `LICENSE-Geist.txt`) | Usadas pelos HTML acima; as mesmas podem ir para `src/static/` |

## Como usar ao implementar uma tela

1. Leia `../design.md` (regras) e a issue da tela.
2. Abra o PNG de cada estado da tela e o HTML correspondente.
3. Reescreva no template Django com classes Tailwind/Basecoat e os componentes compartilhados. **Não copie o HTML daqui:** os estilos inline são do canvas, não do projeto; os valores (cores, tamanhos, espaçamentos) devem virar tokens e classes.
4. O atributo `data-componente="Header"` marca onde um componente compartilhado entra (Header, NavInferior, PainelFiltros…).
5. Links entre telas (`href="Status.html"`) só ligam as telas desta pasta; no projeto, use as rotas do Django.

Na fonte `.dc.html`: `{{ nome }}` é um valor calculado em `renderVals()`; `<sc-if value="{{ x }}">` mostra o bloco se `x` for verdadeiro; `<sc-for list="{{ itens }}" as="it">` repete o bloco; `<dc-import name="Header" logado="{{ true }}">` insere outro arquivo da pasta com essas props. As telas de estado (ex.: `StatusErroVoto`) são o mesmo componente (`Status`) com outra prop (`cenario="erroVoto"`).

Dados, códigos de linha e números são fictícios, só para layout.

## Índice

### Início e busca (RF02)

Rota e template: `/` · `inicio.html`

| Estado | Imagem | HTML | Fonte | Tamanho |
| --- | --- | --- | --- | --- |
| linhas recentes (estado inicial) | [`Main.png`](telas/Main.png) | [`Main.html`](telas/Main.html) | [`Main.dc.html`](fonte/Main.dc.html) | 390×900 |
| buscando: skeleton | [`BuscaCarregando.png`](telas/BuscaCarregando.png) | [`BuscaCarregando.html`](telas/BuscaCarregando.html) | [`BuscaCarregando.dc.html`](fonte/BuscaCarregando.dc.html) | 390×900 |
| resultados da busca | [`BuscaResultados.png`](telas/BuscaResultados.png) | [`BuscaResultados.html`](telas/BuscaResultados.html) | [`BuscaResultados.dc.html`](fonte/BuscaResultados.dc.html) | 390×900 |
| nenhuma linha encontrada | [`BuscaVazia.png`](telas/BuscaVazia.png) | [`BuscaVazia.html`](telas/BuscaVazia.html) | [`BuscaVazia.dc.html`](fonte/BuscaVazia.dc.html) | 390×900 |
| logado, com toast "Conta criada" (RF01) | [`ContaCriada.png`](telas/ContaCriada.png) | [`ContaCriada.html`](telas/ContaCriada.html) | [`ContaCriada.dc.html`](fonte/ContaCriada.dc.html) | 390×900 |

### Status da linha (RF04, RF05)

Rota e template: `/linhas/<id>/` · `relatos/status_linha.html`

| Estado | Imagem | HTML | Fonte | Tamanho |
| --- | --- | --- | --- | --- |
| logado, com dados; um relato já confirmado | [`Status.png`](telas/Status.png) | [`Status.html`](telas/Status.html) | [`Status.dc.html`](fonte/Status.dc.html) | 390×1600 |
| visitante: CTA de login | [`StatusVisitante.png`](telas/StatusVisitante.png) | [`StatusVisitante.html`](telas/StatusVisitante.html) | [`StatusVisitante.dc.html`](fonte/StatusVisitante.dc.html) | 390×1600 |
| sem informação recente | [`StatusSemInfo.png`](telas/StatusSemInfo.png) | [`StatusSemInfo.html`](telas/StatusSemInfo.html) | [`StatusSemInfo.dc.html`](fonte/StatusSemInfo.dc.html) | 390×1120 |
| carregando: skeleton | [`StatusCarregando.png`](telas/StatusCarregando.png) | [`StatusCarregando.html`](telas/StatusCarregando.html) | [`StatusCarregando.dc.html`](fonte/StatusCarregando.dc.html) | 390×1160 |
| erro ao carregar | [`StatusErroCarga.png`](telas/StatusErroCarga.png) | [`StatusErroCarga.html`](telas/StatusErroCarga.html) | [`StatusErroCarga.dc.html`](fonte/StatusErroCarga.dc.html) | 390×844 |
| erro de rede ao confirmar/contestar + toast | [`StatusErroVoto.png`](telas/StatusErroVoto.png) | [`StatusErroVoto.html`](telas/StatusErroVoto.html) | [`StatusErroVoto.dc.html`](fonte/StatusErroVoto.dc.html) | 390×1620 |

### Enviar relato (RF03)

Rota e template: `/linhas/<id>/relatar/` · `relatos/enviar_relato.html`

| Estado | Imagem | HTML | Fonte | Tamanho |
| --- | --- | --- | --- | --- |
| formulário vazio | [`Relatar.png`](telas/Relatar.png) | [`Relatar.html`](telas/Relatar.html) | [`Relatar.dc.html`](fonte/Relatar.dc.html) | 390×1260 |
| enviando | [`RelatarEnviando.png`](telas/RelatarEnviando.png) | [`RelatarEnviando.html`](telas/RelatarEnviando.html) | [`RelatarEnviando.dc.html`](fonte/RelatarEnviando.dc.html) | 390×1260 |
| erro de rede, respostas mantidas | [`RelatarErro.png`](telas/RelatarErro.png) | [`RelatarErro.html`](telas/RelatarErro.html) | [`RelatarErro.dc.html`](fonte/RelatarErro.dc.html) | 390×1260 |
| "Obrigado por colaborar" | [`RelatarObrigado.png`](telas/RelatarObrigado.png) | [`RelatarObrigado.html`](telas/RelatarObrigado.html) | [`RelatarObrigado.dc.html`](fonte/RelatarObrigado.dc.html) | 390×844 |

### Conta (RF01)

Rota e template: `/entrar/` e `/cadastro/` · `contas/entrar.html`, `contas/cadastro.html`

| Estado | Imagem | HTML | Fonte | Tamanho |
| --- | --- | --- | --- | --- |
| e-mail ou senha inválidos | [`Entrar.png`](telas/Entrar.png) | [`Entrar.html`](telas/Entrar.html) | [`Entrar.dc.html`](fonte/Entrar.dc.html) | 390×844 |
| entrando | [`EntrarEnviando.png`](telas/EntrarEnviando.png) | [`EntrarEnviando.html`](telas/EntrarEnviando.html) | [`EntrarEnviando.dc.html`](fonte/EntrarEnviando.dc.html) | 390×844 |
| erro de rede | [`EntrarErroRede.png`](telas/EntrarErroRede.png) | [`EntrarErroRede.html`](telas/EntrarErroRede.html) | [`EntrarErroRede.dc.html`](fonte/EntrarErroRede.dc.html) | 390×844 |
| erros por campo | [`Cadastro.png`](telas/Cadastro.png) | [`Cadastro.html`](telas/Cadastro.html) | [`Cadastro.dc.html`](fonte/Cadastro.dc.html) | 390×1000 |
| erro de rede | [`CadastroErroRede.png`](telas/CadastroErroRede.png) | [`CadastroErroRede.html`](telas/CadastroErroRede.html) | [`CadastroErroRede.dc.html`](fonte/CadastroErroRede.dc.html) | 390×1000 |

### Componentes compartilhados

Rota e template: `base.html` e includes

| Estado | Imagem | HTML | Fonte | Tamanho |
| --- | --- | --- | --- | --- |
| header visitante (o logado está em Componentes) | [`Header.png`](telas/Header.png) | [`Header.html`](telas/Header.html) | [`Header.dc.html`](fonte/Header.dc.html) | 390×64 |
| menu inferior | [`NavInferior.png`](telas/NavInferior.png) | [`NavInferior.html`](telas/NavInferior.html) | [`NavInferior.dc.html`](fonte/NavInferior.dc.html) | 390×72 |
| catálogo: botões, campos, alert, toast, tabs, toggle group, skeleton, empty, escala de status, tokens | [`Componentes.png`](telas/Componentes.png) | [`Componentes.html`](telas/Componentes.html) | [`Componentes.dc.html`](fonte/Componentes.dc.html) | 1200×1780 |

### Painel de dados (RF06, RD07)

Rota e template: `/painel/` · `dados/dashboard/app.py`

| Estado | Imagem | HTML | Fonte | Tamanho |
| --- | --- | --- | --- | --- |
| aba Visão geral | [`PainelVisaoGeral.png`](telas/PainelVisaoGeral.png) | [`PainelVisaoGeral.html`](telas/PainelVisaoGeral.html) | [`PainelVisaoGeral.dc.html`](fonte/PainelVisaoGeral.dc.html) | 1440×1120 |
| aba Lotação | [`PainelLotacao.png`](telas/PainelLotacao.png) | [`PainelLotacao.html`](telas/PainelLotacao.html) | [`PainelLotacao.dc.html`](fonte/PainelLotacao.dc.html) | 1440×900 |
| aba Climatização | [`PainelClimatizacao.png`](telas/PainelClimatizacao.png) | [`PainelClimatizacao.html`](telas/PainelClimatizacao.html) | [`PainelClimatizacao.dc.html`](fonte/PainelClimatizacao.dc.html) | 1440×920 |
| aba Acessibilidade | [`PainelAcessibilidade.png`](telas/PainelAcessibilidade.png) | [`PainelAcessibilidade.html`](telas/PainelAcessibilidade.html) | [`PainelAcessibilidade.dc.html`](fonte/PainelAcessibilidade.dc.html) | 1440×900 |
| aba Qualidade dos dados | [`PainelQualidade.png`](telas/PainelQualidade.png) | [`PainelQualidade.html`](telas/PainelQualidade.html) | [`PainelQualidade.dc.html`](fonte/PainelQualidade.dc.html) | 1440×1060 |
| filtro sem resultados | [`PainelSemDados.png`](telas/PainelSemDados.png) | [`PainelSemDados.html`](telas/PainelSemDados.html) | [`PainelSemDados.dc.html`](fonte/PainelSemDados.dc.html) | 1440×900 |
| barra lateral com filtros | [`PainelFiltros.png`](telas/PainelFiltros.png) | [`PainelFiltros.html`](telas/PainelFiltros.html) | [`PainelFiltros.dc.html`](fonte/PainelFiltros.dc.html) | 280×900 |
| painel no celular | [`PainelMobile.png`](telas/PainelMobile.png) | [`PainelMobile.html`](telas/PainelMobile.html) | [`PainelMobile.dc.html`](fonte/PainelMobile.dc.html) | 390×1460 |
| filtros no celular (Sheet) | [`PainelMobileFiltros.png`](telas/PainelMobileFiltros.png) | [`PainelMobileFiltros.html`](telas/PainelMobileFiltros.html) | [`PainelMobileFiltros.dc.html`](fonte/PainelMobileFiltros.dc.html) | 390×844 |

## Atualizar esta cópia

Quando o canvas mudar, exporte de novo e substitua esta pasta inteira; não edite os arquivos à mão. Mudanças de regra vão em `../design.md`.
