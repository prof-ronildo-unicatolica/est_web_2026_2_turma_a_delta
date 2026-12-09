#!/bin/sh
set -e

python -m pip install -q poetry==2.5.3 poetry-plugin-export pip-audit

cp -a /origem /tmp/core-service
cd /tmp/core-service

export POETRY_VIRTUALENVS_CREATE=false

python - <<'PY'
from pathlib import Path

arquivo = Path("pyproject.toml")
conteudo = arquivo.read_text()

alteracoes = {
    'python = "^3.10"': 'python = "^3.11"',
    'pytest = "^8.0.0"': 'pytest = "^9.2.0"',
}

for antigo, novo in alteracoes.items():
    if antigo not in conteudo:
        raise SystemExit(f"Restricao nao encontrada: {antigo}")
    conteudo = conteudo.replace(antigo, novo, 1)

arquivo.write_text(conteudo)
PY

poetry add fastapi@latest pytest@latest PyJWT@latest
poetry update certifi dnspython pymongo multidict

poetry export --with dev --format requirements.txt --without-hashes --output /tmp/requirements.txt

echo "========== INSTALANDO MODULO NECESSARIO =========="
python -m pip install -q tomli

echo "========== AUDITORIA DE DEPENDENCIAS =========="

set +e
pip-audit --no-deps --requirement /tmp/requirements.txt --format columns --output /relatorio/auditoria-dependencias-simulacao.txt
resultado=$?
set -e

if [ -f /relatorio/auditoria-dependencias-simulacao.txt ]; then
    cat /relatorio/auditoria-dependencias-simulacao.txt
fi

echo "========== RESULTADO: $resultado =========="

if [ "$resultado" -eq 0 ]; then
    echo "Nenhuma vulnerabilidade conhecida encontrada."
elif [ "$resultado" -eq 1 ]; then
    echo "Vulnerabilidades encontradas. Verifique o relatorio."
else
    echo "Auditoria inconclusiva."
fi
