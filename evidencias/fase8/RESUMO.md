# FASE 8 — Validação de infraestrutura e estabilidade

## Resultado geral

As validações previstas foram executadas. As falhas iniciais identificadas durante o processo foram registradas e corrigidas quando aplicável.

| Etapa | Validação | Resultado |
|---|---|---|
| 01 | Build do frontend | Aprovado após instalação das dependências |
| 02 | ESLint | Aprovado |
| 03 | Ruff e Pytest | Aprovado: 66 testes passaram |
| 04 | Docker Compose, build e serviços | Aprovado após correção da configuração de autenticação MongoDB |
| 05 | Migrações Alembic | Aprovado: revisão atual corresponde ao head |
| 06 | Inicialização dos workers | Aprovado |
| 07 | Análise dos logs | Nenhum padrão de erro pesquisado encontrado na janela analisada |
| 08 | Proteção contra sobreposição | Aprovado: duas sessões simultâneas; uma reserva aceita e outra rejeitada |
| 09 | Recuperação após reinicialização | Aprovado após aguardar a inicialização dos serviços |

## Detalhes e evidências

- Frontend: `npm ci` e `npm run build` concluídos com sucesso.
- Qualidade: `npm run lint` concluído com sucesso.
- Backend: Ruff aprovado e Pytest com 66 testes aprovados e 2 avisos de depreciação.
- Reservas: testes atualizados para verificar os três eventos persistidos na Outbox transacional.
- Infraestrutura: configuração e build do Compose aprovados; API, frontend, PostgreSQL, MongoDB e RabbitMQ verificados.
- MongoDB: identificada divergência entre o usuário configurado na URL de conexão e o usuário inicializado no serviço. A configuração local foi corrigida sem registrar credenciais neste relatório.
- Migrações: revisão `6f6ed07a0a27` identificada como revisão atual e head.
- Workers: reservation-worker, audit-worker e outbox-publisher inicializados.
- Logs: análise limitada aos serviços e à janela de tempo registrados no arquivo da etapa 07.
- Concorrência: teste real com duas sessões PostgreSQL simultâneas. Uma reserva foi aceita e a outra rejeitada pela constraint `ex_reservas_quarto_periodo`. Limpeza dos registros temporários concluída.
- Recuperação: após reinicialização, API e frontend responderam HTTP 200; PostgreSQL e MongoDB reportaram estado healthy; workers voltaram a inicializar.

## Limitações

1. A inicialização dos workers não comprova processamento ponta a ponta de mensagens.
2. A análise de logs não representa monitoramento contínuo de produção.
3. Ruff apresentou aviso de configuração depreciada; a verificação terminou com sucesso.

## Arquivos de evidência

Os arquivos numerados nesta pasta registram comandos, resultados, falhas iniciais e revalidações de cada etapa. O relatório JUnit está em `03-pytest-results.xml`.

## Reprodução

Execute os scripts a partir da raiz do repositório:

- `bash scripts/fase8/01-build-frontend.sh`
- `bash scripts/fase8/02-eslint.sh`
- `bash scripts/fase8/03-backend.sh`

As demais validações de infraestrutura estão documentadas nos arquivos de evidência correspondentes. O teste de concorrência PostgreSQL está implementado em `scripts/fase8/08-teste-concorrencia-postgres.py` e sua execução está registrada em `evidencias/fase8/08-teste-concorrencia-postgres.txt`.
