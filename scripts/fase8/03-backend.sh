#!/usr/bin/env bash
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
ARQUIVO="evidencias/fase8/03-backend.txt"
{
  echo "DATA/HORA: $(date '+%Y-%m-%d %H:%M:%S %Z')"
  echo "RUFF: Docker Compose / core-service"
  docker compose run --rm --no-deps --entrypoint poetry core-service run ruff check app tests
  RUFF=$?
  echo "CODIGO RUFF: $RUFF"
  echo "PYTEST: Docker Compose / core-service"
  docker compose run --rm --no-deps -v "$ROOT/evidencias/fase8:/evidencias" --entrypoint poetry core-service run pytest -v --junitxml=/evidencias/03-pytest-results.xml
  PYTEST=$?
  echo "CODIGO PYTEST: $PYTEST"
  if [ "$RUFF" -eq 0 ] && [ "$PYTEST" -eq 0 ]; then
    RESULTADO=0
    echo "RESULTADO: OK"
  else
    RESULTADO=1
    echo "RESULTADO: FALHA"
  fi
  echo "CODIGO DE SAIDA: $RESULTADO"
  exit "$RESULTADO"
} 2>&1 | tee "$ARQUIVO"
exit "${PIPESTATUS[0]}"
