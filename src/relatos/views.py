import json
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.http import urlencode

from relatos.forms import FormularioRelato
from relatos.models import (
    ArCondicionado,
    Confirmacao,
    ConfortoTermico,
    Lotacao,
    Relato,
    VagaPcd,
)
from relatos.regras import (
    RelatoInvalido,
    UsuarioBloqueado,
    UsuarioNaoAutenticado,
    confirmar_relato,
    desfazer_voto,
    registrar_relato,
    status_linha_em_cache,
)
from transporte.models import Linha, Sentido

# Cor e, só na lotação, nível da barra (docs/design.md §6). "neutro" é o
# padrão para quem não está aqui: sem relato válido na janela (RN04).
TOM_E_NIVEL = {
    "lotacao": {
        Lotacao.VAZIO: ("bom", 1),
        Lotacao.MODERADO: ("atencao", 2),
        Lotacao.LOTADO: ("problema", 3),
    },
    "conforto_termico": {
        ConfortoTermico.FRIO: ("atencao", 0),
        ConfortoTermico.AGRADAVEL: ("bom", 0),
        ConfortoTermico.QUENTE: ("problema", 0),
    },
    "ar_condicionado": {
        ArCondicionado.FUNCIONANDO: ("bom", 0),
        ArCondicionado.NAO_FUNCIONANDO: ("problema", 0),
        ArCondicionado.SEM_AR: ("atencao", 0),
    },
    "vaga_pcd": {
        VagaPcd.DISPONIVEL: ("bom", 0),
        VagaPcd.OCUPADA: ("problema", 0),
    },
}


def _adicionar_linha_recente(request, linha):
    recentes = [linha.pk, *request.session.get("linhas_recentes", [])]
    request.session["linhas_recentes"] = list(dict.fromkeys(recentes))[:5]


def _chips_do_relato(relato):
    campos = [
        ("lotacao", relato.lotacao, dict(Lotacao.choices)),
        ("conforto_termico", relato.conforto_termico, dict(ConfortoTermico.choices)),
        ("ar_condicionado", relato.ar_condicionado, dict(ArCondicionado.choices)),
        ("vaga_pcd", relato.vaga_pcd, dict(VagaPcd.choices)),
    ]
    return [
        {"texto": rotulos[valor], "tom": TOM_E_NIVEL[campo].get(valor, ("neutro", 0))[0]}
        for campo, valor, rotulos in campos
        if valor
    ]


def status_da_linha(request, pk):
    linha = get_object_or_404(Linha, pk=pk, ativa=True)
    sentido = request.GET.get("sentido", Sentido.IDA)
    if sentido not in Sentido.values:
        sentido = Sentido.IDA
    _adicionar_linha_recente(request, linha)

    agora = timezone.now()
    status = status_linha_em_cache(linha, sentido)
    relatos = (
        Relato.objects.filter(
            linha=linha,
            sentido=sentido,
            criado_em__gte=agora - timedelta(minutes=settings.RELATO_VALIDADE_MIN),
            substituido_por__isnull=True,
            removido_em__isnull=True,
        )
        .select_related("usuario")
        .order_by("-criado_em")[:10]
    )
    relatos = list(relatos)
    votos_do_usuario = {}
    if request.user.is_authenticated:
        votos_do_usuario = dict(
            Confirmacao.objects.filter(
                relato_id__in=[relato.pk for relato in relatos], usuario=request.user
            ).values_list("relato_id", "ainda_vale")
        )
    configuracoes = [
        ("lotacao", "Lotação", dict(Lotacao.choices)),
        ("conforto_termico", "Conforto térmico", dict(ConfortoTermico.choices)),
        ("ar_condicionado", "Ar-condicionado", dict(ArCondicionado.choices)),
        ("vaga_pcd", "Vaga PCD", dict(VagaPcd.choices)),
    ]
    dimensoes = []
    for campo, nome, valores in configuracoes:
        item = status[campo]
        tom, nivel = TOM_E_NIVEL[campo].get(item["valor"], ("neutro", 0))
        dimensoes.append(
            {
                "campo": campo,
                "nome": nome,
                "valor": valores.get(item["valor"], "Sem informação recente"),
                "relatos": item["relatos"],
                "minutos_atras": item["minutos_atras"],
                "tom": tom,
                "nivel": nivel,
            }
        )
    relatos = [
        {
            "relato": relato,
            "chips": _chips_do_relato(relato),
            "voto": votos_do_usuario.get(relato.pk),
        }
        for relato in relatos
    ]
    return render(
        request,
        "relatos/status_linha.html",
        {
            "linha": linha,
            "sentido": sentido,
            "sentidos": Sentido.choices,
            "dimensoes": dimensoes,
            "relatos": relatos,
            "agora": agora,
        },
    )


@login_required
def enviar_relato(request, pk):
    linha = get_object_or_404(Linha, pk=pk, ativa=True)
    if request.method == "POST":
        formulario = FormularioRelato(request.POST)
        if formulario.is_valid():
            try:
                dados = formulario.cleaned_data.copy()
                sentido = dados.pop("sentido")
                relato = registrar_relato(request.user, linha, sentido, **dados)
            except RelatoInvalido as erro:
                for campo, mensagens in erro.args[0].items():
                    for mensagem in mensagens:
                        formulario.add_error(
                            campo if campo in formulario.fields else None, mensagem
                        )
            except UsuarioNaoAutenticado:
                messages.error(request, "Entre na sua conta para enviar um relato.")
                return redirect("login")
            except UsuarioBloqueado:
                messages.error(request, "Sua conta está bloqueada e não pode enviar relatos.")
            else:
                _adicionar_linha_recente(request, linha)
                messages.success(request, "Relato enviado! Obrigado por colaborar.")
                resumo = _chips_do_relato(relato)
                if relato.prefixo_veiculo:
                    resumo = [
                        *resumo,
                        {"texto": f"Veículo {relato.prefixo_veiculo}", "tom": "neutro"},
                    ]
                return render(
                    request,
                    "relatos/enviar_relato.html",
                    {"linha": linha, "enviado": True, "relato": relato, "resumo": resumo},
                )
    else:
        sentido = request.GET.get("sentido", Sentido.IDA)
        if sentido not in Sentido.values:
            sentido = Sentido.IDA
        formulario = FormularioRelato(initial={"sentido": sentido})
    return render(
        request,
        "relatos/enviar_relato.html",
        {"formulario": formulario, "linha": linha},
    )


def _item_do_relato(request, relato):
    relato = Relato.objects.select_related("usuario").get(pk=relato.pk)
    voto = (
        Confirmacao.objects.filter(relato=relato, usuario=request.user)
        .values_list("ainda_vale", flat=True)
        .first()
    )
    return {"relato": relato, "chips": _chips_do_relato(relato), "voto": voto}


def _resposta_htmx_do_voto(request, relato, toast):
    html = render_to_string(
        "relatos/_relato_item.html", {"item": _item_do_relato(request, relato)}, request=request
    )
    return HttpResponse(html, headers={"HX-Trigger": json.dumps({"toast": toast})})


@login_required
def votar_relato(request, pk):
    if request.method != "POST":
        return redirect("inicio")
    relato = get_object_or_404(Relato.objects.select_related("linha"), pk=pk)
    em_htmx = bool(request.headers.get("HX-Request"))
    toast = None
    try:
        valor = request.POST.get("ainda_vale", "")
        if valor == "desfazer":
            desfazer_voto(request.user, relato)
            toast = {
                "category": "info",
                "title": "Voto desfeito",
                "description": "Você pode votar de novo quando quiser.",
            }
        elif valor in ("true", "false"):
            confirmacao = confirmar_relato(request.user, relato, valor == "true")
            if confirmacao.ainda_vale:
                toast = {
                    "category": "success",
                    "title": "Confirmação registrada",
                    "description": "Obrigado! Isso deixa o status mais confiável.",
                }
            else:
                # RF05: depois de contestar, a pessoa pode relatar como está agora.
                toast = {
                    "category": "success",
                    "title": "Contestação registrada",
                    "description": "Obrigado! O relato perde peso no status.",
                }
        else:
            raise RelatoInvalido({"ainda_vale": ["Selecione uma opção válida."]})
    except RelatoInvalido as erro:
        mensagem = next(iter(erro.args[0].values()))[0]
        if em_htmx:
            return _resposta_htmx_do_voto(
                request,
                relato,
                {
                    "category": "destructive",
                    "title": "Não foi possível votar",
                    "description": mensagem,
                },
            )
        messages.error(request, mensagem)
    except UsuarioNaoAutenticado:
        # A conta sumiu no meio da requisição: volta ao login em vez de erro 500.
        destino = f"{reverse('login')}?{urlencode({'next': request.get_full_path()})}"
        if em_htmx:
            return HttpResponse(headers={"HX-Redirect": destino})
        messages.error(request, "Entre na sua conta para votar.")
        return redirect(destino)
    except UsuarioBloqueado:
        mensagem = "Sua conta está bloqueada e não pode votar."
        if em_htmx:
            return _resposta_htmx_do_voto(
                request,
                relato,
                {"category": "destructive", "title": "Conta bloqueada", "description": mensagem},
            )
        messages.error(request, mensagem)
    else:
        if em_htmx:
            return _resposta_htmx_do_voto(request, relato, toast)
        messages.success(request, toast["description"])
    destino = reverse("linha_status", args=[relato.linha_id])
    return redirect(f"{destino}?{urlencode({'sentido': relato.sentido})}")
