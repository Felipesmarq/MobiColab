from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand

from dados.mock.gerador import DOMINIO_MOCK
from transporte.models import Linha


class Command(BaseCommand):
    help = (
        "Deixa o ambiente pronto para demonstração: linhas de desenvolvimento, dados "
        "mockados até hoje e camada ouro para o painel. Rodar de novo não refaz o mock."
    )

    def add_arguments(self, parser):
        parser.add_argument("--dias", type=int, help="Dias de mock (padrão: o do config.yaml)")
        parser.add_argument(
            "--forcar", action="store_true", help="Refaz o mock mesmo se já existir"
        )

    def handle(self, *args, dias=None, forcar=False, **options):
        if not Linha.objects.exists():
            self.stdout.write("Carregando as linhas de desenvolvimento…")
            call_command("loaddata", "linhas_dev", verbosity=0)

        tem_mock = get_user_model().objects.filter(email__endswith="@" + DOMINIO_MOCK).exists()
        if forcar or not tem_mock:
            self.stdout.write("Gerando os dados mockados (leva cerca de um minuto)…")
            argumentos = ["--limpar"] if tem_mock else []
            if dias:
                argumentos += ["--dias", str(dias)]
            call_command("gerar_mock", *argumentos)
        else:
            self.stdout.write("Dados mockados já existem; use --forcar para gerar de novo.")

        call_command("pipeline")
        self.stdout.write(self.style.SUCCESS("Demonstração pronta."))
