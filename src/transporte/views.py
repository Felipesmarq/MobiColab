from django.db.models import Case, IntegerField, Q, Value, When
from django.shortcuts import render

from transporte.models import Linha

RECENTES_NA_SESSAO = "linhas_recentes"


def inicio(request):
    termo = request.GET.get("q", "").strip()
    linhas = Linha.objects.filter(ativa=True)
    if termo:
        linhas = linhas.filter(Q(codigo__icontains=termo) | Q(nome__icontains=termo))
    recentes = request.session.get(RECENTES_NA_SESSAO, [])
    if recentes:
        linhas = linhas.order_by(
            Case(
                *[When(pk=pk, then=Value(indice)) for indice, pk in enumerate(recentes)],
                default=Value(len(recentes)),
                output_field=IntegerField(),
            ),
            "codigo",
        )
    else:
        linhas = linhas.order_by("codigo")
    linhas = list(linhas)
    if termo:
        titulo_lista = "Resultado da busca"
    elif recentes:
        titulo_lista = "Suas linhas recentes"
    else:
        titulo_lista = "Linhas disponíveis"
    return render(
        request,
        "inicio.html",
        {"linhas": linhas, "termo": termo, "titulo_lista": titulo_lista},
    )
