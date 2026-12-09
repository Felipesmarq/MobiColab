from django import forms

from relatos.models import ArCondicionado, ConfortoTermico, Lotacao, VagaPcd
from transporte.models import Sentido


class FormularioRelato(forms.Form):
    """Toggle Group (RF03, issue #90): cada dimensão é um `RadioSelect` estilizado
    como botões no template; "Não informar" é só mais uma opção do grupo, então
    nenhum JS de "desmarcar" é necessário."""

    sentido = forms.ChoiceField(choices=Sentido.choices, widget=forms.HiddenInput)
    lotacao = forms.ChoiceField(
        label="Lotação",
        choices=Lotacao.choices,
        widget=forms.RadioSelect(attrs={"class": "sr-only"}),
        error_messages={"required": "Escolha a lotação para enviar."},
    )
    conforto_termico = forms.ChoiceField(
        label="Conforto térmico",
        choices=[("", "Não informar"), *ConfortoTermico.choices],
        required=False,
        widget=forms.RadioSelect(attrs={"class": "sr-only"}),
    )
    ar_condicionado = forms.ChoiceField(
        label="Ar-condicionado",
        choices=[("", "Não informar"), *ArCondicionado.choices],
        required=False,
        widget=forms.RadioSelect(attrs={"class": "sr-only"}),
    )
    vaga_pcd = forms.ChoiceField(
        label="Vaga PCD",
        choices=[("", "Não informar"), *VagaPcd.choices],
        required=False,
        widget=forms.RadioSelect(attrs={"class": "sr-only"}),
    )
    prefixo_veiculo = forms.CharField(
        label="Prefixo do veículo",
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={"class": "input", "autocomplete": "off"}),
    )
