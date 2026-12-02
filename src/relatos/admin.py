from django import forms
from django.conf import settings
from django.contrib import admin, messages
from django.contrib.admin.helpers import ActionForm
from django.db.models import Count, Q

from .models import Confirmacao, Relato
from .regras import RelatoInvalido, remover_relato


class ConfirmacaoInline(admin.TabularInline):
    model = Confirmacao
    extra = 0
    fields = ("usuario", "ainda_vale", "criado_em")
    readonly_fields = fields
    can_delete = False


class RemovidoFilter(admin.SimpleListFilter):
    title = "removido"
    parameter_name = "removido"

    def lookups(self, request, model_admin):
        return (("sim", "Sim"), ("nao", "Não"))

    def queryset(self, request, queryset):
        if self.value() == "sim":
            return queryset.filter(removido_em__isnull=False)
        if self.value() == "nao":
            return queryset.filter(removido_em__isnull=True)
        return queryset


class FilaRevisaoFilter(admin.SimpleListFilter):
    """Fila de revisão do RF07: relatos ativos com contestações ≥ `LIMIAR_CONTESTACAO`."""

    title = "fila de revisão"
    parameter_name = "fila"

    def lookups(self, request, model_admin):
        return (("revisar", f"Com {settings.LIMIAR_CONTESTACAO}+ contestações"),)

    def queryset(self, request, queryset):
        if self.value() == "revisar":
            return queryset.filter(
                removido_em__isnull=True, _contestacoes__gte=settings.LIMIAR_CONTESTACAO
            )
        return queryset


class ModeracaoActionForm(ActionForm):
    """Barra de ações com o campo de motivo, exigido para remover (RF07)."""

    motivo = forms.CharField(label="Motivo", required=False, max_length=200)


@admin.register(Relato)
class RelatoAdmin(admin.ModelAdmin):
    """Moderação de relatos (RF07).

    Filtre por "fila de revisão" para ver os relatos com muitas contestações, ordene
    por contestações e use as ações: remover (com motivo) ou bloquear os autores.
    """

    list_display = (
        "criado_em",
        "linha",
        "sentido",
        "lotacao",
        "ar_condicionado",
        "usuario",
        "contestacoes",
        "removido",
    )
    list_filter = (
        FilaRevisaoFilter,
        RemovidoFilter,
        "sentido",
        "lotacao",
        "ar_condicionado",
        "linha__modal",
    )
    search_fields = ("linha__codigo", "linha__nome", "usuario__email", "prefixo_veiculo")
    date_hierarchy = "criado_em"
    autocomplete_fields = ["linha"]
    raw_id_fields = ("usuario", "substituido_por", "removido_por")
    inlines = [ConfirmacaoInline]
    action_form = ModeracaoActionForm
    actions = ["remover", "bloquear_autores"]

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("linha", "usuario")
            .annotate(_contestacoes=Count("confirmacoes", filter=Q(confirmacoes__ainda_vale=False)))
        )

    @admin.display(description="contestações", ordering="_contestacoes")
    def contestacoes(self, obj):
        return obj._contestacoes

    @admin.display(boolean=True)
    def removido(self, obj):
        return obj.removido

    @admin.action(description="Remover relatos selecionados (informe o motivo)")
    def remover(self, request, queryset):
        motivo = request.POST.get("motivo", "")
        if not motivo.strip():
            self.message_user(request, "Informe o motivo da remoção.", messages.ERROR)
            return
        removidos = 0
        for relato in queryset:
            try:
                remover_relato(relato, request.user, motivo)
                removidos += 1
            except RelatoInvalido:
                pass  # já removido: o registro original fica
        self.message_user(request, f"{removidos} relato(s) removido(s).", messages.SUCCESS)

    @admin.action(description="Bloquear autores dos relatos selecionados")
    def bloquear_autores(self, request, queryset):
        autores = {relato.usuario for relato in queryset if relato.usuario.is_active}
        for autor in autores:
            autor.is_active = False
            autor.save(update_fields=["is_active"])
        self.message_user(
            request,
            f"{len(autores)} usuário(s) bloqueado(s). A consulta pública continua aberta a eles.",
            messages.SUCCESS,
        )


@admin.register(Confirmacao)
class ConfirmacaoAdmin(admin.ModelAdmin):
    list_display = ("criado_em", "relato", "usuario", "ainda_vale")
    list_filter = ("ainda_vale",)
    raw_id_fields = ("relato", "usuario")
