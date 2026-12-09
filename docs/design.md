# MobiColab — Design do app e do painel

Este documento é a fonte da verdade do visual do MobiColab: tokens, componentes, estados de tela e regras de acessibilidade. As telas de referência estão no canvas de design [MobiColab — redesign](https://claude.ai/artifact/WwnxZXaCbRb7BZtvnKsdo5) (acesso restrito) e, exportadas como PNG e HTML, em [`design/`](design/README.md). Quando o canvas e este documento divergirem, vale este documento. Requisitos: RNF01 e RNF04 em [`spec.md`](spec.md); issue-mãe #69.

## 1. Princípios

1. **Uma mão, 360 px.** Toda tela funciona em 360 px de largura, com as ações principais ao alcance do polegar (menu na base, botão principal largo).
2. **WCAG 2.1 AA.** Texto com contraste de 4,5:1, bordas de campo e marcas de gráfico com 3:1, foco sempre visível, rótulo em todo campo.
3. **Cor nunca é a única pista.** O valor está sempre escrito ("Lotado"); cor, ícone e barra só reforçam.
4. **Rede instável não apaga nada.** Toda ação de envio tem estado de carregamento e de erro, e o formulário mantém o que foi preenchido (RNF03).
5. **Sem valor velho como atual.** Sem relato válido, a tela diz "Sem informação recente"; nunca mostra um valor antigo (RF04).
6. **Consultar é livre.** O visitante vê tudo; só relatar e votar pedem conta (RF01).

## 2. Stack visual

| Peça | Como entra | Por quê |
| --- | --- | --- |
| Tailwind CSS v4 | CLI standalone, `python scripts/tailwind.py` (ADR 0027) | Já é a base do projeto; sem Node |
| Basecoat | CSS copiado para o repositório e importado em `tailwind/entrada.css`, sem npm (ADR a registrar) | É o shadcn/ui em HTML + Tailwind, sem React; aceita temas do shadcn |
| Fonte Geist | Arquivos `.woff2` servidos de `src/static/` | Fonte padrão do shadcn; sem depender de CDN |
| HTMX | `src/static/js/htmx.min.js` (ADR 0027) | Envios e trocas parciais sem recarregar a página |
| Componentes | Includes em `src/templates/componentes/` (ou django-cotton, se o time preferir) | Uma marcação por componente, reaproveitada em todas as telas |

Quem muda classes nos templates roda `python scripts/tailwind.py` e commita o CSS gerado (ADR 0027).

## 3. Tokens

Os tokens viram variáveis CSS no tema (`:root`) e seguem os nomes do shadcn, para o Basecoat lê-los sem adaptação.

### 3.1 Cores

| Token | Valor | Uso | Contraste em branco |
| --- | --- | --- | --- |
| `--primary` | `#1e3a8a` (blue-900) | Botão principal, links, seleção, destaque nos gráficos | 10,4:1 |
| `--primary-foreground` | `#fafafa` | Texto sobre o primary | — |
| `--foreground` | `#09090b` | Texto principal | 19,8:1 |
| `--muted-foreground` | `#71717a` | Texto de apoio, legendas, bordas de campo | 4,8:1 |
| `--muted` / `--secondary` | `#f4f4f5` | Fundo de abas, badge secundário, skeleton | — |
| `--border` | `#e4e4e7` | Borda de cards e separadores (decorativa) | — |
| `--background` | `#fafafa` (página) e `#ffffff` (cards) | Fundos | — |
| `--destructive` | `#b91c1c` (red-700) | Erros e ação destrutiva | 6,5:1 |
| `--problema` | `#c2410c` (orange-700) | Valor ruim no status ("Lotado", "Não funcionando") e falha nos gráficos | 5,2:1 |
| `--atencao` | `#a16207` (yellow-700) | Valor intermediário ("Moderado") | 4,9:1 |
| `--ring` | `#1e3a8a` | Contorno de foco | 10,4:1 |
| `--chart-1…4` | `#1e3a8a`, `#2563eb`, `#3b82f6`, `#bfdbfe` | Escala sequencial dos gráficos | — |

`#71717a` sobre `#f4f4f5` fica abaixo de 4,5:1: texto de apoio vai sobre fundo branco. Barras de gráfico usam no mínimo `#3b82f6` (3,7:1); `#bfdbfe` só aparece com rótulo escrito dentro.

### 3.2 Tipografia

| Papel | Tamanho / peso | Exemplo |
| --- | --- | --- |
| Título da tela | 24–26 px / 600, `letter-spacing: -0.025em` | "Enviar relato" |
| Título de seção | 16–17 px / 600 | "Relatos recentes" |
| Texto | 15–16 px / 400 | Descrições, parágrafos |
| Campo de formulário | 16 px | Evita o zoom automático no iOS |
| Rótulo e botão | 14–15 px / 500 | "E-mail", "Entrar" |
| Apoio | 13 px / 400, `--muted-foreground` | "7 relatos · há 2 min" |
| Mínimo | 12 px / 500 | Badges, eixos de gráfico |
| Painel: indicador | 30 px / 600, números tabulares | "4.812" |

### 3.3 Raio, espaço e sombra

- Raio base `0.5rem` (8 px): botões, campos, badges (6 px). Cards usam 12–14 px.
- Espaçamento em múltiplos de 4 px; entre blocos de uma tela, 20–24 px; padding lateral da tela, 16 px.
- Sombra só `0 1px 2px rgba(0,0,0,0.05)` em cards e botões; o toast usa a sombra grande do shadcn.

## 4. Ajustes sobre o shadcn padrão

Estes desvios são intencionais. Não "corrija" para o padrão do shadcn sem rever a acessibilidade.

| Padrão do shadcn | No MobiColab | Motivo |
| --- | --- | --- |
| Botão com 36 px de altura | 44 px (secundários) a 52 px (ação principal) | Alvo de toque mínimo de 44 px (RNF01) |
| Borda de campo `#e4e4e7` | `#71717a` | Contraste de 3:1 para limites de componente (WCAG 1.4.11) |
| Anel de foco semitransparente | Contorno sólido de 2 px em `--ring`, deslocado 2 px | Foco visível com contraste suficiente |
| Destructive `#dc2626` | `#b91c1c` | Mantém o vermelho que o site já usava, com mais contraste |
| Header escuro ou com logo grande | Header branco com borda, logo azul | Padrão shadcn, mantendo a identidade pelo azul |

## 5. Componentes

| Componente | Quando usar | Variantes | Obrigatório de acessibilidade |
| --- | --- | --- | --- |
| Header | Topo de toda tela do app | Visitante (Entrar, Criar conta) e logado (Sair) | Logo é link para o início com `aria-label` |
| Menu inferior | Base de toda tela do app | Item ativo: Início ou Painel | `<nav aria-label>`, `aria-current="page"` no ativo |
| Button | Ações | default, outline, secondary, ghost, destructive | `<button>` ou `<a>` reais; `disabled` + `aria-busy` durante envio |
| Input + Label | Campos | normal, inválido | `<label for>`; no erro, `aria-invalid="true"` e `aria-describedby` apontando para a mensagem |
| Alert | Mensagem que fica na tela | default, destructive | `role="alert"` para erro, `role="status"` para informação |
| Toast (Sonner) | Retorno de ação que some sozinho | sucesso, erro com ação | Área em `aria-live="polite"`; botão de fechar com `aria-label`; some em 5 s |
| Badge | Rótulos curtos | default, secondary, outline, destructive | Texto sempre legível; nunca só cor |
| Card | Agrupar conteúdo | normal, tracejado (sem dado) | Título em heading real (`h2`/`h3`) |
| Tabs | Sentido ida/volta | — | `role="tablist"`, `role="tab"`, `aria-selected` |
| Toggle Group | Opções do relato | não marcado, marcado, faltando (erro) | `<fieldset>` + `<legend>`; cada opção com `aria-pressed` |
| Skeleton | Enquanto o HTMX carrega | linha da busca, card de status, relato | `aria-hidden="true"` no skeleton e `aria-busy="true"` na região |
| Empty | Ausência de dados | busca sem resultado, sem relatos, painel sem dados | Título, explicação e uma ação |
| Card de status | Cada dimensão no status da linha | bom, atenção, problema, sem dado | Valor escrito; barra de 3 níveis com `aria-hidden` |
| Sheet | Filtros do painel no celular | — | `role="dialog"`, `aria-modal`, título ligado por `aria-labelledby` |

## 6. Escala de status

| Nível | Cor | Exemplos | Forma |
| --- | --- | --- | --- |
| Bom | `--primary` | Vazio, Agradável, Ar funcionando, Vaga disponível | Card sólido |
| Atenção | `--atencao` | Moderado, Frio, Sem ar | Card sólido |
| Problema | `--problema` | Lotado, Quente, Não funcionando, Vaga ocupada | Card sólido |
| Sem dado | `--muted-foreground` | "Sem informação recente" | Card com borda tracejada |

A lotação também mostra uma barra de 3 segmentos (1 = vazio, 3 = lotado). Nos relatos, cada valor é um badge outline com um ponto na cor do nível.

## 7. Estados de tela com HTMX

| Estado | Como fazer | O que a pessoa vê |
| --- | --- | --- |
| Carregando | `hx-indicator` mostra o skeleton; `hx-disabled-elt` desativa o botão | Skeleton ou botão "Enviando…" com spinner |
| Erro de validação | A view devolve o partial do formulário com o form do Django ligado aos dados | Erro em cada campo + resumo no topo com links |
| Erro de rede | Ouvir `htmx:sendError` e `htmx:responseError`, mostrar o Alert sem trocar o formulário | "Não foi possível enviar…" e botão "Tentar novamente"; nada é apagado |
| Sucesso | Cabeçalho `HX-Trigger` dispara o toast; `messages` do Django também vira toast no `base.html` | Toast "Relato enviado", "Conta criada" etc. |
| Vazio | Componente Empty | Explicação + ação ("Limpar busca") |
| Sem informação recente | Card tracejado + Empty na lista de relatos | Convite para relatar |

Confirmar/contestar (RF05) usa `hx-post` no próprio relato: a resposta é o card do relato atualizado ("Você confirmou. Obrigado!" + "Desfazer"), sem redirect. As abas Ida/Volta trocam só o bloco de status, com `hx-push-url` para o link continuar válido.

## 8. Textos-padrão

Escreva em português simples, na segunda pessoa, sem jargão técnico.

| Situação | Texto |
| --- | --- |
| Status sem relatos | "Sem informação recente" |
| Relato enviado | "Obrigado por colaborar!" |
| Erro de rede | "Não foi possível enviar" + "Suas respostas continuam marcadas…" |
| Botão depois de erro | "Tentar novamente" (formulário) / "Tentar de novo" (recarregar) |
| Login inválido | "E-mail ou senha inválidos." (nunca diz qual dos dois) |
| Campo obrigatório do relato | "Escolha a lotação para enviar." |
| Busca vazia | "Nenhuma linha encontrada para “…”" + sugestão de termo |
| Voto registrado | "Você confirmou. Obrigado!" / "Você contestou. Obrigado!" |
| Visitante na tela de status | "Entrar para enviar relato" / "Entre para confirmar ou contestar os relatos." |

## 9. Painel de dados

- O [RD07 — decisões visuais](dados/06-decisoes-visuais.md) define o **conteúdo** de cada gráfico (tipo, escala, intervalos, regras de taxa). Este documento define só o **visual**: tema, cards, tipografia e filtros.
- Tema em `.streamlit/config.toml`: `primaryColor = "#1e3a8a"`, fundo branco, texto `#09090b`.
- Barra lateral: marca, filtros compartilhados (modal, linha, período, faixa horária) e o aviso de que só há agregados. As abas (`st.tabs`) continuam, com a pergunta como título.
- Indicadores em `st.metric`; uma legenda de leitura abaixo de cada gráfico; aviso de DADOS MOCKADOS no topo enquanto os dados forem mockados.
- No celular: barra lateral recolhida, indicadores em 2 colunas, tabelas viram lista.
- **Decisão em aberto:** a escala do mapa de calor de lotação é vermelha no RD07 e azul no canvas. O Design decide e registra aqui.

## 10. Mapa das telas

| Tela | Rota | Template | Requisito | Estados obrigatórios | Canvas |
| --- | --- | --- | --- | --- | --- |
| Início / buscar linha | `/` | `inicio.html` | RF02 | recentes, buscando, resultados, vazio | [Main](https://claude.ai/artifact/WwnxZXaCbRb7BZtvnKsdo5#artboard-Main) |
| Status da linha | `/linhas/<id>/` | `relatos/status_linha.html` | RF04, RF05 | com dados, visitante, sem informação, carregando, erro ao carregar, erro ao votar | [Status](https://claude.ai/artifact/WwnxZXaCbRb7BZtvnKsdo5#artboard-Status) |
| Enviar relato | `/linhas/<id>/relatar/` | `relatos/enviar_relato.html` | RF03 | formulário, campo faltando, enviando, erro de rede, obrigado | [Relatar](https://claude.ai/artifact/WwnxZXaCbRb7BZtvnKsdo5#artboard-Relatar) |
| Entrar | `/entrar/` | `contas/entrar.html` | RF01 | credenciais inválidas, entrando, erro de rede | [Entrar](https://claude.ai/artifact/WwnxZXaCbRb7BZtvnKsdo5#artboard-Entrar) |
| Criar conta | `/cadastro/` | `contas/cadastro.html` | RF01 | erros por campo, erro de rede, conta criada (toast no Início) | [Cadastro](https://claude.ai/artifact/WwnxZXaCbRb7BZtvnKsdo5#artboard-Cadastro) |
| Painel | `/painel/` | `dados/dashboard/app.py` | RF06, RD07 | 5 abas, sem dados, celular | [PainelVisaoGeral](https://claude.ai/artifact/WwnxZXaCbRb7BZtvnKsdo5#artboard-PainelVisaoGeral) |
| Moderação | `/admin/` | Django Admin padrão | RF07 | fora do redesenho | — |

## 11. Checklist de revisão do PR

- [ ] A tela funciona em 360 px e com uma mão; nada corta nem sobrepõe
- [ ] Todos os estados da seção 10 existem e foram testados (incluindo rede lenta e offline no DevTools)
- [ ] Navegação completa só com teclado, com foco visível
- [ ] Fluxo testado com leitor de tela (NVDA ou TalkBack); mensagens dinâmicas são anunciadas
- [ ] Lighthouse de acessibilidade ≥ 90 (#67)
- [ ] Cores e tamanhos vêm dos tokens (seção 3), sem valores soltos
- [ ] Textos seguem a seção 8
- [ ] CSS do Tailwind regenerado e commitado
