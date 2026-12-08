# Fase 7 — Qualidade e SonarQube

## Análise estática

Projeto: est-web-2026-2-turma-a-delta

Análise SonarQube:
- Status: SUCCESS
- Analysis ID: a1fd2e12-d398-4b72-b5ca-02e9d041c4c7
- Bugs: 3 antes, 0 depois
- Code Smells: 3 antes, 0 depois
- Vulnerabilidades: 0
- Security Hotspots: 0
- Apontamentos abertos: 0
- Cobertura reportada: 0.0%

A cobertura permanece em 0.0%, pois não foi apresentado relatório de cobertura ao SonarQube.

## Validações

- Testes unitários: 13 aprovados, 0 falhas.
- ESLint: aprovado, sem erros ou avisos.
- Build Vite: aprovado.
- E2E: não executados.

## Limitação dos testes E2E

O Playwright está instalado e configurado para Chromium, com baseURL http://localhost:5173.

A execução não foi realizada porque o Docker Compose não conseguiu interpolar variáveis obrigatórias ausentes no ambiente. As verificações HTTP também confirmaram que frontend e API estavam indisponíveis.

Nenhum teste E2E foi marcado como aprovado.

## Evidências

- test-unit-antes.log
- test-unit.log
- lint-antes.log
- lint.log
- build.log
- sonar-antes.log
- sonar-depois.txt
- e2e-nao-executado.txt
