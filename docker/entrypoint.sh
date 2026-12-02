#!/bin/sh
set -e

python manage.py migrate --noinput

# Demonstração pronta com um só `docker compose up`: linhas, mock e camada ouro.
# Na primeira vez leva cerca de um minuto; depois só atualiza a ouro (PREPARAR_DEMO=0 desliga).
if [ "${PREPARAR_DEMO:-0}" = "1" ]; then
    python manage.py preparar_demo
fi

exec "$@"
