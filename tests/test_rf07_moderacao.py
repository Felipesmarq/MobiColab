"""RF07 — moderação (issue #61).

A fila de revisão e as ações ficam no Django Admin (ADR 0011, ADR 0014): relatos
com contestações ≥ `LIMIAR_CONTESTACAO` entram na fila; remover exige motivo e
registra quando e por quem; bloquear o autor desativa a conta.
"""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from relatos.models import Confirmacao, Relato
from relatos.regras import RelatoInvalido, UsuarioBloqueado, registrar_relato, remover_relato
from transporte.models import Linha, Modal, Sentido

pytestmark = pytest.mark.django_db

LISTA = "admin:relatos_relato_changelist"


@pytest.fixture
def linha():
    return Linha.objects.create(codigo="060", nome="CDU", modal=Modal.ONIBUS, destino_ida="CDU")


@pytest.fixture
def moderador_logado(client):
    moderador = get_user_model().objects.create_superuser(email="mod@exemplo.com", password="x")
    client.force_login(moderador)
    client.moderador = moderador
    return client


def _relato(linha, email, contestacoes=0):
    autor, _ = get_user_model().objects.get_or_create(email=email)
    relato = Relato.objects.create(
        usuario=autor, linha=linha, sentido=Sentido.IDA, lotacao="vazio", criado_em=timezone.now()
    )
    for i in range(contestacoes):
        votante = get_user_model().objects.create_user(email=f"v{i}-{relato.pk}@exemplo.com")
        Confirmacao.objects.create(relato=relato, usuario=votante, ainda_vale=False)
    return relato


def _na_fila(client):
    resposta = client.get(reverse(LISTA), {"fila": "revisar"})
    assert resposta.status_code == 200
    return {r.pk for r in resposta.context["cl"].result_list}


def test_fila_traz_so_relatos_com_contestacoes_no_limite(moderador_logado, linha, settings):
    settings.LIMIAR_CONTESTACAO = 3
    suspeito = _relato(linha, "troll@exemplo.com", contestacoes=3)
    _relato(linha, "ok@exemplo.com", contestacoes=2)
    ja_removido = _relato(linha, "velho@exemplo.com", contestacoes=4)
    remover_relato(ja_removido, moderador_logado.moderador, "teste")

    assert _na_fila(moderador_logado) == {suspeito.pk}


def test_acao_remover_registra_quando_quem_e_motivo(moderador_logado, linha):
    relato = _relato(linha, "troll@exemplo.com", contestacoes=3)

    moderador_logado.post(
        reverse(LISTA),
        {"action": "remover", "_selected_action": [relato.pk], "motivo": "Relato falso"},
    )

    relato.refresh_from_db()
    assert relato.removido_em is not None
    assert relato.removido_por == moderador_logado.moderador
    assert relato.motivo_remocao == "Relato falso"


def test_remover_sem_motivo_nao_remove(moderador_logado, linha):
    relato = _relato(linha, "troll@exemplo.com", contestacoes=3)

    resposta = moderador_logado.post(
        reverse(LISTA),
        {"action": "remover", "_selected_action": [relato.pk], "motivo": "  "},
        follow=True,
    )

    relato.refresh_from_db()
    assert relato.removido_em is None
    assert "Informe o motivo" in resposta.content.decode()


def test_remover_relato_ja_removido_mantem_o_registro_original(moderador_logado, linha):
    relato = _relato(linha, "troll@exemplo.com")
    remover_relato(relato, moderador_logado.moderador, "primeiro motivo")
    with pytest.raises(RelatoInvalido):
        remover_relato(relato, moderador_logado.moderador, "segundo motivo")
    relato.refresh_from_db()
    assert relato.motivo_remocao == "primeiro motivo"


def test_acao_bloquear_autor_impede_login_e_relato_mas_nao_a_consulta(moderador_logado, linha):
    relato = _relato(linha, "troll@exemplo.com", contestacoes=3)
    autor = relato.usuario
    autor.set_password("senha-forte-12345")
    autor.save()

    moderador_logado.post(
        reverse(LISTA), {"action": "bloquear_autores", "_selected_action": [relato.pk]}
    )

    autor.refresh_from_db()
    assert not autor.is_active
    with pytest.raises(UsuarioBloqueado):
        registrar_relato(autor, linha, Sentido.IDA, "lotado")

    moderador_logado.logout()
    resposta = moderador_logado.post(
        reverse("login"), {"username": autor.email, "password": "senha-forte-12345"}
    )
    assert resposta.status_code == 200  # volta ao formulário: login recusado
    assert moderador_logado.get(reverse("linha_status", args=[linha.pk])).status_code == 200
