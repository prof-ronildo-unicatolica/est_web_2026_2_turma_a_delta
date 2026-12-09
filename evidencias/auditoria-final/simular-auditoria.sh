#!/bin/sh
set -e

python -m pip install -q poetry==2.5.3 poetry-plugin-export pip-audit

cp -a /origem /tmp/core-service
cd /tmp/core-service

export POETRY_VIRTUALENVS_CREATE=false

echo "========== AJUSTANDO RESTRICOES NA COPIA =========="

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
print("Restricoes ajustadas na copia.")
PY

echo "========== ATUALIZANDO DEPENDENCIAS DIRETAS =========="

poetry add fastapi@latest pytest@latest PyJWT@latest

echo "========== ATUALIZANDO SOMENTE DEPENDENCIAS TRANSITIVAS AFETADAS =========="

poetry update certifi dnspython pymongo multidict

echo "========== VALIDANDO CONFIGURACAO =========="

poetry check

echo "========== VERSOES RESOLVIDAS =========="

for pacote in fastapi starlette pytest pytest-asyncio pyjwt certifi dnspython pymongo motor multidict sqlalchemy passlib; do
    echo "----- $pacote -----"
    poetry show "$pacote"
done

echo "========== EXECUTANDO TESTES DO BACKEND =========="

set +e
poetry run pytest -q
resultado_testes=$?
set -e

echo "========== EXPORTANDO DEPENDENCIAS =========="

poetry export --with dev --format requirements.txt --without-hashes --output /tmp/requirements.txt

echo "========== EXECUTANDO AUDITORIA =========="

set +e
pip-audit --no-deps --requirement /tmp/requirements.txt --format columns --output /relatorio/auditoria-dependencias-simulacao.txt
resultado_auditoria=$?
set -e

cat /relatorio/auditoria-dependencias-simulacao.txt

echo "========== RESUMO =========="

echo "Codigo dos testes: $resultado_testes"
echo "Codigo da auditoria: $resultado_auditoria"

if [ "$resultado_testes" -eq 0 ]; then
    echo "TESTES: aprovados."
else
    echo "TESTES: falharam ou precisam de ambiente adicional."
fi

if [ "$resultado_auditoria" -eq 0 ]; then
    echo "AUDITORIA: nenhuma vulnerabilidade conhecida encontrada."
else
    echo "AUDITORIA: verificar o relatorio gerado."
fi

echo "O projeto original nao foi alterado."
