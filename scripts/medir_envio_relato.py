"""Mede o tempo HTTP do envio de relato em uma instância de teste do MobiColab."""

import argparse
import getpass
import http.cookiejar
import json
import math
import os
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

LIMITE_P95_MS = 1000
TIMEOUT_SEGUNDOS = 10


def csrf(cookies):
    for cookie in cookies:
        if cookie.name == "csrftoken":
            return cookie.value
    raise ValueError("O site não enviou o cookie CSRF.")


def preparar_sessao(url, email, senha, codigo):
    cookies = http.cookiejar.CookieJar()
    sessao = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies))
    login = f"{url}/entrar/"
    with sessao.open(login, timeout=TIMEOUT_SEGUNDOS) as resposta:
        resposta.read()
    campos = {"username": email, "password": senha, "csrfmiddlewaretoken": csrf(cookies)}
    requisicao = urllib.request.Request(
        login, urllib.parse.urlencode(campos).encode(), {"Referer": login}
    )
    with sessao.open(requisicao, timeout=TIMEOUT_SEGUNDOS) as resposta:
        if urllib.parse.urlsplit(resposta.url).path == "/entrar/":
            raise ValueError("Login recusado. Verifique a conta de teste.")

    consulta = urllib.parse.urlencode({"q": codigo})
    with sessao.open(f"{url}/api/linhas/?{consulta}", timeout=TIMEOUT_SEGUNDOS) as resposta:
        linhas = json.load(resposta)
    linha = next((linha for linha in linhas if linha["codigo"] == codigo), None)
    if linha is None:
        raise ValueError(f"Linha {codigo} indisponível.")
    destino = f"{url}/linhas/{linha['id']}/relatar/"
    return sessao, cookies, destino


def enviar(sessao, cookies, destino):
    dados = urllib.parse.urlencode({"sentido": "ida", "lotacao": "moderado"}).encode()
    requisicao = urllib.request.Request(
        destino,
        dados,
        {"HX-Request": "true", "X-CSRFToken": csrf(cookies), "Referer": destino},
    )

    inicio = time.perf_counter()
    with sessao.open(requisicao, timeout=TIMEOUT_SEGUNDOS) as resposta:
        corpo = resposta.read()
        duracao = (time.perf_counter() - inicio) * 1000
        if resposta.url != destino or b"Obrigado por colaborar!" not in corpo:
            raise ValueError("A resposta não confirmou o envio do relato.")
    return duracao


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--email", required=True, help="Conta cadastrada na instância de teste")
    parser.add_argument("--linha", default="061", help="Código da linha")
    parser.add_argument("--amostras", type=int, default=50)
    parser.add_argument("--aquecimento", type=int, default=5)
    args = parser.parse_args()
    if args.amostras < 1 or args.aquecimento < 0:
        parser.error("Informe pelo menos uma amostra e aquecimento maior ou igual a zero.")

    senha = os.environ.get("MOBICOLAB_BENCH_SENHA") or getpass.getpass("Senha da conta de teste: ")
    try:
        sessao, cookies, destino = preparar_sessao(
            args.url.rstrip("/"), args.email, senha, args.linha
        )
        for _ in range(args.aquecimento):
            enviar(sessao, cookies, destino)
    except (ValueError, urllib.error.URLError, TimeoutError) as erro:
        print(f"Falha na preparação da medição: {erro}", file=sys.stderr)
        return 1

    tempos = []
    falhas = 0
    for tentativa in range(1, args.amostras + 1):
        try:
            tempos.append(enviar(sessao, cookies, destino))
        except (ValueError, urllib.error.URLError, TimeoutError) as erro:
            falhas += 1
            print(f"Envio {tentativa} falhou: {erro}", file=sys.stderr)

    print(f"Envios confirmados: {len(tempos)}/{args.amostras}. Falhas: {falhas}.")
    if not tempos:
        return 1
    tempos.sort()
    p95 = tempos[math.ceil(0.95 * len(tempos)) - 1]
    print(f"Mediana: {statistics.median(tempos):.2f} ms")
    print(f"p95: {p95:.2f} ms")
    print(f"Máximo: {tempos[-1]:.2f} ms")
    return int(falhas > 0 or p95 >= LIMITE_P95_MS)


if __name__ == "__main__":
    raise SystemExit(main())
