# Tempo de envio de relatos (RNF02)

Medição em 10/12/2026 com Django 5.2.18, Python 3.12 e PostgreSQL 16.16, rodando localmente no mesmo ambiente. A aplicação foi testada a partir da revisão `defafe3`, pelo formulário web autenticado na linha 061, sentido ida. Cada envio informou somente a lotação. As execuções foram sequenciais, com uma conta de teste e aquecimento separado.

| Cenário | Aquecimento | Envios confirmados | Falhas | Mediana | p95 | Máximo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| HTTP local, do POST à leitura da resposta completa | 5 | 50/50 | 0 | 23,57 ms | 27,45 ms | 32,22 ms |
| Chromium 156 em 360 × 800 px, do envio à confirmação visível, com 4G emulado | 3 | 30/30 | 0 | 297,00 ms | 307,45 ms | 317,66 ms |

Na emulação, o perfil de rede usou 150 ms de latência, 1,6 Mbit/s de download e 0,75 Mbit/s de upload. O navegador usou a mesma instância local. Em ambos os cenários, o p95 corresponde à observação de posição `ceil(0,95 × n)` após ordenar as durações.

Os dois p95 ficaram abaixo da meta de 1 s nos cenários testados. O uso em rede móvel real, com concorrência e infraestrutura de publicação, fica fora desta medição.

## Reproduzir a medição HTTP

Suba uma instância local com PostgreSQL seguindo o [README](../README.md#como-rodar). Cadastre uma conta de teste pelo site e execute o script na raiz do repositório. Ele consulta o código da linha, autentica a conta e pede a senha no terminal. Use uma instância de teste porque cada envio grava um relato no banco. Envios sucessivos na mesma linha e sentido exercitam a regra de substituição.

```bash
python scripts/medir_envio_relato.py --email sua-conta-de-teste@example.com --linha 061
```

O comando usa 50 amostras e 5 envios de aquecimento por padrão. Ele retorna um código de erro se algum envio medido falhar ou se o p95 chegar a 1 s.
