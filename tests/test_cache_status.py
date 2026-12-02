"""Cache do status da linha (fase 2, issue #62, ADR 0030).

O status é servido do cache por até `STATUS_CACHE_SEGUNDOS` e apagado quando
algo que o muda acontece naquela linha e sentido: relato novo, voto ou remoção.
"""

import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache

from relatos.models import Relato
from relatos.regras import (
    confirmar_relato,
    registrar_relato,
    remover_relato,
    status_linha_em_cache,
)
from transporte.models import Linha, Modal, Sentido

pytestmark = pytest.mark.django_db


@pytest.fixture
def linha():
    return Linha.objects.create(codigo="060", nome="CDU", modal=Modal.ONIBUS, destino_ida="CDU")


def _usuario(email):
    return get_user_model().objects.create_user(email=email)


def _lotacao(linha, sentido=Sentido.IDA):
    return status_linha_em_cache(linha, sentido)["lotacao"]["valor"]


def test_segunda_consulta_vem_do_cache(linha, django_assert_num_queries):
    status_linha_em_cache(linha, Sentido.IDA)
    with django_assert_num_queries(0):
        status_linha_em_cache(linha, Sentido.IDA)


def test_relato_novo_apaga_o_cache_daquela_linha_e_sentido(
    linha, django_capture_on_commit_callbacks
):
    assert _lotacao(linha) is None
    with django_capture_on_commit_callbacks(execute=True):
        registrar_relato(_usuario("a@exemplo.com"), linha, Sentido.IDA, "lotado")
    assert _lotacao(linha) == "lotado"


def test_voto_e_remocao_tambem_apagam(linha, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        relato = registrar_relato(_usuario("a@exemplo.com"), linha, Sentido.IDA, "lotado")
    assert status_linha_em_cache(linha, Sentido.IDA)["lotacao"]["relatos"] == 1

    with django_capture_on_commit_callbacks(execute=True):
        confirmar_relato(_usuario("b@exemplo.com"), relato, False)
        confirmar_relato(_usuario("c@exemplo.com"), relato, False)
    peso_contestado = status_linha_em_cache(linha, Sentido.IDA)["lotacao"]["valor"]
    assert peso_contestado is None  # duas contestações zeram o peso (RN02)

    with django_capture_on_commit_callbacks(execute=True):
        remover_relato(Relato.objects.get(pk=relato.pk), _usuario("mod@exemplo.com"), "teste")
    assert status_linha_em_cache(linha, Sentido.IDA)["lotacao"]["relatos"] == 0


def test_outra_linha_ou_sentido_nao_perde_o_cache(
    linha, django_capture_on_commit_callbacks, django_assert_num_queries
):
    status_linha_em_cache(linha, Sentido.VOLTA)
    with django_capture_on_commit_callbacks(execute=True):
        registrar_relato(_usuario("a@exemplo.com"), linha, Sentido.IDA, "lotado")
    with django_assert_num_queries(0):
        status_linha_em_cache(linha, Sentido.VOLTA)


def test_cache_expira_pelo_tempo(linha, settings, monkeypatch):
    settings.STATUS_CACHE_SEGUNDOS = 30
    chamadas = {}

    def guarda(chave, valor, timeout):
        chamadas["timeout"] = timeout

    monkeypatch.setattr(cache, "set", guarda)
    status_linha_em_cache(linha, Sentido.IDA)
    assert chamadas["timeout"] == 30
