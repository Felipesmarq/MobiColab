# Validação de acessibilidade do fluxo de relato

Verificação de RNF01 e RNF04 em 09/12/2026 ([issue #67](https://github.com/Felipesmarq/MobiColab/issues/67)).

## Lighthouse

Lighthouse 13.7.0 com Chromium 156, emulação móvel de 360 × 800 px e categoria Acessibilidade. O status foi aberto como visitante. O formulário de relato foi auditado com uma conta de teste autenticada.

| Tela | Antes | Depois |
| --- | ---: | ---: |
| Busca | 100 | 100 |
| Status da linha 061 | 100 | 100 |
| Enviar relato | 100 | 100 |
| Cadastro | 100 | 100 |
| Login | 100 | 100 |

A nota automatizada cobre os critérios auditados pelo Lighthouse. A navegação e os anúncios dinâmicos foram verificados separadamente.

## Orca e teclado

Com Orca 48.1, Chromium e AT-SPI2, o fluxo foi concluído por teclado em 360 px. A saída de fala do Orca foi registrada em texto no ambiente de teste.

1. Entrar com uma conta de teste e usar **Pular para o conteúdo** para chegar à busca.
2. Pesquisar **061**, aguardar o anúncio “1 linha para 061” e abrir Piedade.
3. Usar **Volta → Cais de Santa Rita**, verificar o foco no link de sentido e seguir para **Enviar relato**.
4. Chegar à opção **Vazio** com Tab, selecionar com Espaço e enviar. O Orca identificou o controle como botão de opção e anunciou “Obrigado por colaborar! heading 1” ao receber o foco na confirmação.

Um teste de teclado separado simulou a perda de conexão no envio. O aviso ficou visível, a seleção permaneceu preenchida, o botão **Tentar novamente** recuperou o foco e o reenvio terminou na confirmação. Também foi verificada a seleção entre opções pelas setas com o leitor desativado.

## Ajustes aplicados

- Tornar o conteúdo principal um destino de foco e anunciar os resultados da busca em uma região persistente.
- Usar links nativos para ida e volta, identificar o sentido atual e preservar o foco durante a atualização via HTMX.
- Exibir e anunciar a falha de envio, preservar os campos e levar o foco para a confirmação quando o relato for gravado.

Os testes automatizados de busca, status, envio, rede instável, cadastro, login e layout passaram. Este registro cobre o fluxo verificado com Orca e Chromium. A cobertura de outros leitores e navegadores pode ser registrada em verificações futuras.
