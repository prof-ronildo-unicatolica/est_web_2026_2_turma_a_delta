# Fase 7 — Qualidade e SonarQube

## 1. Análise estática

Projeto: Est Web 2026.2 Turma A Delta

Chave do projeto: Est-Web-2026.2-Turma-A-Delta

SonarQube Community Build: 26.12.0.136340

- Análise: SUCCESS
- Analysis ID: eb618153-46b2-44a0-bdcc-23bffe475439
- Quality Gate: OK
- Bugs: 0
- Vulnerabilidades: 0
- Code Smells: 0
- Security Hotspots: 0
- Duplicação de código: 0,0%
- Linhas de código (NCLOC): 4.260
- Cobertura reportada: 0,0%

A cobertura permanece em 0,0%, pois não foi enviado relatório de cobertura ao SonarQube. Isso não representa falha dos testes unitários.

A análise inicial registrada em sonar-antes.log não foi concluída com sucesso por erro de autenticação. Portanto, não é possível comprovar uma comparação quantitativa entre os indicadores anteriores e posteriores.

O processamento apresentou um aviso de ausência de informações de histórico Git em três arquivos. Esse aviso não impediu a conclusão da análise.

## 2. Testes e validações

- Testes unitários: 20 aprovados, 0 falhas.
- ESLint: aprovado.
- Build Vite: aprovado.
- E2E: não executados.

## 3. Testes E2E não executados

O Playwright está instalado e configurado para Chromium, com baseURL http://localhost:5173.

A execução não foi realizada porque o Docker Compose não conseguiu interpolar variáveis obrigatórias ausentes no ambiente. As verificações HTTP também indicaram indisponibilidade do frontend e da API.

Nenhum teste E2E foi considerado aprovado.

## 4. Evidências

- test-unit-final.log
- lint-final.log
- build-final.log
- sonar-analise-chave-corrigida.log
- sonar-indicadores.json
- sonar-quality-gate.json
- e2e-nao-executado.txt
- git-status.txt
- git-diff-stat.txt

## 5. Funcionalidades e alterações

- Extração da validação de datas para frontend/src/utils/searchValidation.js.
- Criação de testes unitários para validação de datas.
- Integração da validação extraída na HomePage.
- Melhorias de acessibilidade nos campos de data e mensagens de erro.
- Preservação dos comportamentos existentes da página.
