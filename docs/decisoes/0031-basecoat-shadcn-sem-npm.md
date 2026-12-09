# 0031 — Basecoat (shadcn/ui em HTML) copiado para o repositório, sem npm

- **Data:** 08/12/2026
- **Fase:** 2
- **Status:** aceita
- **Requisitos ligados:** RNF01, RNF04; issue-mãe #69, issue #84

## Contexto

O Design entregou um canvas com a linha visual nova (`docs/design.md`, exportado em
`docs/design/`), baseada no tema shadcn/ui, para substituir o Tailwind avulso do layout
atual (ADR 0027). O projeto não tem Node nem npm (só Tailwind CLI standalone e HTMX
copiados como arquivo), e isso não muda agora.

Basecoat é o shadcn/ui implementado em HTML + Tailwind puro, sem React nem Radix —
exatamente o formato que falta para adotar o tema sem introduzir uma toolchain.

## Decisão

- **Pacote `basecoat-css` 1.4.5, baixado do npm (via `unpkg`/`registry.npmjs.org`) e
  copiado para `tailwind/basecoat/`**, preservando a estrutura de pastas do pacote
  (`base/`, `components/`, `styles/`) para que os `@import` relativos continuem
  resolvendo. Usamos o pacote de tema padrão ("Vega"), que já importa base + todos os
  componentes + a pele visual — a mesma composição que `@import "basecoat-css";`
  (instalação via npm) geraria, só que com os arquivos no repositório em vez de
  `node_modules`. `tailwind/basecoat/LICENSE.md` (MIT) acompanha a cópia.
- **`tailwind/entrada.css`** importa `./basecoat/basecoat.css` logo depois de
  `tailwindcss`, e depois `./mobicolab.css` (tokens e ajustes do MobiColab) — na mesma
  ordem que o Basecoat recomenda para quem usa Tailwind CLI em vez de npm.
- **`tailwind/mobicolab.css`** define os tokens da seção 3 do `docs/design.md`
  (`--primary`, `--destructive`, `--problema`, `--atencao` etc., em hexadecimal, por
  cima dos `oklch()` padrão do Basecoat) e os ajustes da seção 4: botão de 44 px
  (e `data-size="xl"` de 52 px para a ação principal), borda de campo em `--input`
  (não `--border`), foco em contorno sólido (não o anel translúcido do Tailwind) e
  badge com raio de 6 px (não pílula). A fonte Geist entra por `@font-face`, com os
  `.woff2` em `src/static/fonts/` (os mesmos arquivos do canvas, licença OFL).
- **JS mínimo:** `basecoat.min.js` (registro/observador dos componentes) e
  `toast.min.js` (o Sonner do Basecoat), copiados para `src/static/js/`, do mesmo jeito
  que o HTMX (ADR 0027). `src/static/js/toasts.js` (próprio do MobiColab) liga o
  toaster às mensagens do Django e ao evento `toast` disparado pelo cabeçalho
  `HX-Trigger`.
- **`src/templates/componentes/`**: `header.html` e `nav_inferior.html` (Header e Menu
  inferior) passam a ser os únicos lugares que desenham esse HTML; `base.html` os inclui
  nos blocks `header` e `menu`. Button, Input+Label, Alert, Badge, Card, Skeleton e Empty
  não ganharam include próprio — são convenções de classes do Basecoat
  (`.btn[data-variant=…]`, `.input`, `.alert`, `.badge[data-variant=…]`, `.card`,
  `.skeleton`, `.empty`), copiadas na tela que as usa, como o próprio shadcn recomenda.
  O catálogo em `/_componentes/` (view `componentes`, só quando `settings.DEBUG`) reproduz
  cada um para comparação com `docs/design/telas/Componentes.png`.

## Alternativas consideradas

- **shadcn/ui com React:** descartada. Puxaria um front-end React inteiro para dentro de
  um monólito Django server-rendered (ADR 0017); o ganho de componentes prontos não paga
  essa mudança de arquitetura.
- **Tailwind puro, sem biblioteca de componentes:** descartada. Reescrever manualmente
  cada estado (foco, `aria-invalid`, variantes de botão, toast com swipe e pilha) que o
  Basecoat já resolve é retrabalho sem motivo, e aumenta a chance de divergir da
  acessibilidade que o canvas pede.
- **Basecoat via CDN:** descartada pelo mesmo motivo do Tailwind CDN na ADR 0027 — o app
  dependeria de um serviço externo para renderizar.
- **Copiar só os componentes usados (`components/*.css` um a um) em vez do pacote de tema
  inteiro:** descartada por ora. O Basecoat separa estrutura (`components/`) de pele
  (`styles/vega.css`, que estiliza todos os componentes de uma vez); usar só uma fração
  exigiria também recortar `styles/vega.css` por componente, manualmente, a cada
  atualização. Copiamos o pacote de tema completo — a mesma composição que a instalação
  padrão por npm gera — e aceitamos o CSS de componentes não usados (ainda não há `tabs`,
  `toggle group` nem `sheet` nas telas; entram nas issues que os usam, sem precisar copiar
  mais nada, pois já estão no pacote).

## Consequências

- **Raio do tema (`--radius: 0.5rem`):** vale para toda a escala do Basecoat
  (`rounded-sm/md/lg/xl`), não px a px por componente; o resultado (botão e campo com
  ~6 px, card com ~12 px) fica dentro da faixa do `docs/design.md`, não exatamente nela.
  Se o Design pedir precisão maior, o ajuste é por componente em `mobicolab.css`.
- **CSS maior:** `src/static/css/tailwind.css` cresce (~330 KB antes de gzip) porque o
  Basecoat embute todos os componentes do tema, mesmo os que o MobiColab ainda não usa
  (ex.: `dialog`, `combobox`). Fica para depois, se o peso da página virar problema
  (RNF02).
- **Atualizar o Basecoat** é baixar de novo o pacote `basecoat-css` do npm e substituir
  `tailwind/basecoat/` por inteiro — os arquivos não devem ser editados à mão.
- **`python scripts/tailwind.py` continua bastando**: a versão fixada do Tailwind CLI
  (v4.1.11, ADR 0027) já compila o Basecoat sem ajuste.
- `base.html`, `contas/entrar.html`, `contas/cadastro.html`, `inicio.html` e
  `relatos/*.html` ainda não foram redesenhados (issues #85–#90): eles continuam com o
  conteúdo de antes, só herdando o header, o menu, a fonte e os tokens novos.
