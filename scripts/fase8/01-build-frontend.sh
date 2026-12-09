#!/usr/bin/env bash
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
ARQUIVO="evidencias/fase8/01-build-frontend.txt"
{
  echo "DATA/HORA: $(date '+%Y-%m-%d %H:%M:%S %Z')"
  echo "COMANDOS: cd frontend && npm ci && npm run build"
  cd frontend
  npm ci
  RESULTADO=$?
  if [ "$RESULTADO" -eq 0 ]; then
    npm run build
    RESULTADO=$?
  fi
  cd "$ROOT"
  echo "CODIGO DE SAIDA: $RESULTADO"
  if [ "$RESULTADO" -eq 0 ]; then
    echo "RESULTADO: OK"
  else
    echo "RESULTADO: FALHA"
  fi
  exit "$RESULTADO"
} 2>&1 | tee "$ARQUIVO"
exit "${PIPESTATUS[0]}"
