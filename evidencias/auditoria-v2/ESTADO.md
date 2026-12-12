# Estado da Auditoria Técnica V2

Projeto: est_web_2026_2_turma_a_delta
Origem: develop
Branch: chore/auditoria-completa-v2

## Etapas

| Etapa | Resultado | Situação |
|---|---|---|
| 0 - Preparação e .env | OK | Credenciais protegidas; Compose validado |
| 1 - Inventário completo | OK | Dez specs E2E, quatro migrações e estrutura mapeadas |
| 2 - Análise do código | Concluída | Autenticação, autorização, reservas, concorrência, Outbox, RabbitMQ e workers analisados |
| 3 - Análise estática e dependências | Concluída | Ruff, ESLint, npm audit e pip-audit executados |
| 4 - README versus código | Concluída | Rotas do backend e frontend comparadas com os READMEs |
| 5 - Infraestrutura | Concluída | Compose, build, containers, bancos, RabbitMQ, workers, health check e frontend validados |
| 6 - Testes automatizados | Concluída | 66 testes backend, 20 testes unitários frontend, lint e 10 testes E2E aprovados |
| 7 - Testes funcionais | Concluída | Execução conjunta final dos dez cenários E2E: 10 passed |
| 8 - Reteste e fechamento | Em finalização | Documentação e dez E2E conferidos; falta revisão final e consolidação |

## Achados confirmados
- Cadeia Alembic: inicial -> unique_nome_cidade -> impede_sobreposicao_de_reservas -> cria_tabela_outbox_events.
- Dez specs E2E identificadas.
- Backend: 63 testes encontrados em sete arquivos; 22 em test_reservas.py.
- Scripts separados de concorrência PostgreSQL e integração E2E de workers existem.
- Arquivo `her to docker compose"` contém saída de `git diff --stat`.
- Backup SQL versionado contém 12 tabelas e 12 blocos COPY; não contém INSERT.

## Correções
- Nenhuma alteração no código da aplicação foi realizada.
- Seis arquivos de testes E2E foram corrigidos para consultar dinamicamente os IDs de cidades, hotéis e quartos, eliminando UUIDs fixos obsoletos.
- Os seis cenários corrigidos passaram no reteste.

## Pendências
- Comparar README e documentação com o comportamento real do código.
- Executar uma rodada final conjunta dos dez cenários E2E.
- Concluir a revisão geral do frontend e o fechamento da auditoria.


## Etapa 2 — achados adicionais de integridade
- Confirmada restrição PostgreSQL `ex_reservas_quarto_periodo`, com intervalo semiaberto `[)` e exclusão de períodos sobrepostos para reservas Pendente/Confirmada.
- Script de concorrência usa duas threads, barreira sincronizada e exige exatamente uma inserção aceita e uma rejeitada pela restrição.
- Rota de criação grava reserva e três eventos Outbox na mesma transação; executa rollback em exceção.
- Testes unitários de reservas usam mocks; não comprovam sozinhos persistência ou rollback real.
- Execução real do script de concorrência confirmada: uma reserva aceita e outra rejeitada pela restrição PostgreSQL.
- Auditoria de cancelamento, Outbox e workers concluída, com riscos de confiabilidade registrados.

- Cancelamento altera status para `Cancelada` e confirma a transação; a restrição parcial deixa de considerar o período após o commit.
- Worker de reservas confirma a reserva antes de publicar auditoria diretamente no RabbitMQ; risco de perda de evento se a publicação falhar após o commit, pois o processamento pode não repetir a publicação quando a reserva já não estiver Pendente.

- Evidências anteriores da Fase 8 confirmam execução real do teste de concorrência PostgreSQL: uma reserva aceita e outra rejeitada pela restrição.
- Evidências anteriores da Fase 8 confirmam integração da Outbox, worker de reservas e worker de auditoria: três eventos publicados e registrados no MongoDB.
- O teste E2E documentado não representa uma chamada HTTP ao endpoint de reservas nem comprova o worker de sincronização do catálogo.
- O repositório MongoDB do catálogo usa replace_one com upsert e delete_one por _id; operações repetidas sobre o mesmo identificador são compatíveis com reprocessamento; não foi identificada proteção contra eventos fora de ordem nem cobertura específica do worker.

- Sincronização do catálogo: eventos de atualização/remoção são registrados na Outbox; MongoDB usa replace_one com upsert e delete_one por _id.
- Não foram encontrados testes específicos do worker de sincronização nem do repositório MongoDB do catálogo.
- Não foi identificada proteção visível contra eventos de catálogo processados fora de ordem; uma atualização antiga posterior a uma remoção pode recriar o documento.
- O E2E existente da Fase 8 valida Outbox, worker de reservas e auditoria, mas não valida sincronização do catálogo.

- Segurança: cadastro público força is_admin=False; rotas de escrita do catálogo exigem get_current_admin; autenticação usa JWT Bearer e hash bcrypt.
- CORS permite credenciais, métodos e cabeçalhos amplos; a lista de origens efetiva depende de CORS_ORIGINS.
- Foi encontrada senha literal "admin123" no seed de usuários MongoDB. A conta é criada ativa e permanece como dívida de configuração; não foi identificada utilização fora do seed.

- JWT usa HS256 por configuração padrão, assina claims sub/iat/exp e valida assinatura e expiração; testes unitários cobrem criação, decodificação e expiração.
- Senhas do PostgreSQL usam bcrypt; schema limita senha a 72 bytes para compatibilidade com bcrypt.
- Seed MongoDB cria usuário ativo admin@hotel.com com senha literal admin123 e papel admin_master, sem variável de ambiente para a senha.
- O fluxo de login da API consulta usuários PostgreSQL; a busca no código não identificou utilização da coleção MongoDB users fora do seed.
- Testes unitários verificam privilégios e propriedade em reservas com dependências simuladas; o cadastro público não aceita is_admin.

- CORS efetivo no .env lista apenas localhost:5173 e a origem GitHub Codespaces do frontend; métodos e cabeçalhos permanecem configurados como wildcard.
- A coleção MongoDB users é criada pelo seed com credencial administrativa fixa, mas a busca no código não encontrou fluxo de login/autorização que consulte essa coleção. O login da API usa PostgreSQL.
- A conta MongoDB padrão deve ser tratada como achado de segurança e dívida de configuração; não foi alterada nesta auditoria.

### Encerramento da Etapa 2 — análise de código
- Mapa de autorização: catálogo administrativo protegido por get_current_admin; reservas e /auth/me exigem usuário autenticado.
- Testes unitários cobrem restrições de propriedade e privilégios em reservas, mas usam dependências simuladas.
- Não foi encontrada utilização da coleção MongoDB users fora do seed; seed cria credencial administrativa fixa.
- CORS lista origens explícitas no .env, mas métodos e cabeçalhos estão liberados por wildcard.
- A análise estática de autenticação/autorização foi concluída sem alteração de código.

### Etapa 3 — validação do ambiente
- Iniciada a verificação de configuração Docker Compose, estado dos containers, health check e disponibilidade do pytest.

### Etapa 3 — diagnóstico inicial
- docker compose config -q passou.
- Nenhum container estava em execução ou listado pelo projeto no momento da verificação.
- No diagnóstico inicial, o health check da API e o pytest no container ficaram pendentes por indisponibilidade do serviço; a pendência foi superada posteriormente, com API saudável e 66 testes backend aprovados.
- Próxima ação: diagnosticar Docker, imagens, containers existentes e espaço em disco antes de iniciar qualquer serviço.

- Diagnóstico Docker: daemon disponível, sem containers, imagens ou volumes existentes; espaço em disco com 19 GB livres na verificação.
- No momento do diagnóstico inicial, os nove serviços estavam definidos no Compose, mas ainda não haviam sido construídos ou iniciados; posteriormente, o build e a inicialização dos nove serviços foram validados.
- Próximo passo: conferir Dockerfiles, dependências, health checks e dependências entre serviços antes de construir imagens.

- ALERTA DE SEGURANÇA: a saída de docker compose config exibiu credenciais no resultado da auditoria. Os valores devem ser considerados comprometidos.
- Rotação local dos segredos do .env executada: PostgreSQL, MongoDB, RabbitMQ, URLs de conexão e JWT.
- Nenhum container, volume ou dado existente foi removido. A validação silenciosa docker compose config -q deve passar antes de iniciar os serviços.

- Rotação dos segredos locais concluída e validação silenciosa do Compose aprovada.
- Próxima verificação: inspeção dos Dockerfiles, versão Python/Poetry, scripts do frontend e arquivos .dockerignore antes de construir imagens.

- Inspeção dos Dockerfiles concluída: backend Python 3.11/Poetry; frontend Node 20 com build multi-stage e Nginx unprivileged.
- Registro anterior da configuração do Compose sanitizado para remover linhas com credenciais e URLs de conexão.
- Próxima verificação: contextos de build, exclusões .dockerignore, configuração Nginx e estrutura do Compose antes da construção das imagens.

- Contextos de build, .dockerignore e Nginx inspecionados; validação silenciosa do Compose aprovada.
- Próxima verificação: ordem de inicialização, dependências, healthchecks e tratamento de conexão dos workers antes do build.

- Compose validado sem exibir variáveis secretas.
- Ordem de inicialização e workers inspecionados; riscos de publicação de auditoria e dependência por service_started registrados, sem alterações no código.
- Build das imagens Docker executado; consultar 03-validacao-ambiente/08-build-imagens.txt para o resultado completo.

- Diagnóstico após a inicialização: containers ativos e bancos saudáveis, mas logs iniciais registraram corrida de migração (tabela outbox_events ainda inexistente) e recusas temporárias de conexão ao RabbitMQ.
- Verificação seguinte: confirmar estado final do Alembic, existência da tabela, healthcheck HTTP e recuperação dos workers.
- Migrações concluídas na revisão head, tabela outbox_events presente e healthcheck da API saudável.
- Workers ativos, com uma reinicialização cada durante a inicialização. Verificação complementar de conexões RabbitMQ, filas e frontend registrada em 12-validacao-rabbitmq-frontend.txt.
- Infraestrutura validada: API, frontend, bancos, RabbitMQ, três consumidores e filas.
- Execução da suíte automatizada do backend registrada em 04-testes/01-pytest-backend.txt.
- Suíte backend executada: 66 testes passaram, sem falhas; três avisos de depreciação registrados.
- Testes unitários e lint do frontend registrados em 04-testes/02-testes-frontend.txt.


## Resultado consolidado da validação

### Infraestrutura
- `docker compose config -q` aprovado.
- Imagens Docker construídas.
- PostgreSQL, MongoDB e RabbitMQ saudáveis.
- Migrações Alembic na revisão head e tabela `outbox_events` presente.
- Health check da API aprovado.
- Frontend respondeu com HTTP 200.
- Três consumidores RabbitMQ ativos e filas verificadas.
- Houve reinicializações de workers durante a inicialização; a recuperação e o estado final foram verificados.

### Testes automatizados
- Backend: 66 testes aprovados; três avisos de depreciação.
- Frontend: 20 testes unitários aprovados.
- ESLint: aprovado sem warnings.
- E2E inicial: quatro cenários passaram e seis falharam devido a UUIDs fixos obsoletos.
- Após a correção dos seis arquivos de teste, os seis cenários selecionados passaram: `6 passed (40.5s)`.
- Log do reteste: `04-testes/06-playwright-reteste.txt`.
- Posteriormente, os dez cenários E2E foram executados juntos após as correções, com resultado aprovado: 10 passed (42.5s).

### Integridade das evidências
- As evidências anteriores da Fase 6 foram preservadas.
- Os resultados, vídeos, capturas de tela e traces do Playwright foram mantidos em `04-testes/`.
- A pasta de testes contém aproximadamente 41 MB de artefatos; avaliar sua inclusão no commit separadamente.
- `git diff --check` aprovado na última verificação.

### Situação final
A análise de código, a validação de infraestrutura, a análise estática e de dependências e a conferência da documentação foram concluídas. As suítes backend e frontend passaram. Os seis testes E2E corrigidos passaram no reteste, e a execução conjunta final dos dez cenários também foi aprovada. A auditoria encontra-se em revisão final de consistência e consolidação das evidências.

Nenhuma alteração foi feita no código da aplicação durante esta auditoria; as únicas alterações de código realizadas foram nos seis arquivos de testes E2E, para substituir identificadores fixos por dados dinâmicos.

---

## Atualização da auditoria — 11/12/2026

### Etapa 3 — Análise estática e dependências

<badge color="success">Concluída</badge>

- Ruff backend: aprovado (`All checks passed!`).
- Poetry: verificação do lockfile executada com o README disponível; foram identificados avisos de depreciação na configuração do `pyproject.toml`.
- Frontend ESLint: aprovado, sem warnings.
- `npm audit`: zero vulnerabilidades.
- `pip-audit` sobre o `poetry.lock`: 54 pacotes extraídos e nenhuma vulnerabilidade conhecida encontrada.
- A auditoria do lockfile utilizou versões fixadas, mas sem hashes (`--no-deps`).
- A auditoria do ambiente da imagem identificou 15 ocorrências de vulnerabilidades em `pip 24.0` e `setuptools 79.0.1`. Essas ocorrências não foram encontradas na auditoria dos pacotes do lockfile.
- Não foram realizadas atualizações de dependências.

### Situação consolidada

- Etapa 3 concluída.
- Nenhuma alteração no código da aplicação.
- Nenhuma dependência atualizada.
- As seis correções anteriores continuam restritas aos testes E2E.
- Etapas 4, 6 e 7 concluídas; comparação dos READMEs e execução conjunta dos dez E2E aprovadas. Etapa 8 concluída: revisão de consistência realizada e evidências consolidadas.


## Atualização da auditoria — 11/12/2026 (continuação)

### Etapa 4 — README versus implementação

- Backend: rotas de saúde, autenticação, catálogo e reservas conferidas com os decorators e os routers registrados em `main.py`.
- Frontend: rotas públicas, de cliente e administrativas conferidas com `ROTAS` em `App.jsx` e `ROTAS_ADMIN` em `AdminArea.jsx`.
- Os caminhos documentados nos READMEs correspondem às rotas verificadas.
- Ressalva: a API possui operações administrativas para comodidades e quartos, mas o frontend não possui telas administrativas específicas para essas entidades.
- Etapa 4 concluída.

### Etapas 6 e 7 — Resultado final dos testes

- Backend: 66 testes aprovados.
- Frontend unitário: 20 testes aprovados.
- ESLint: aprovado.
- Playwright: execução conjunta dos dez cenários aprovada (`10 passed (42.5s)`).
- O log da execução final está em `04-testes/06-playwright-final.log`.
- O relatório JUnit anterior da Fase 6 foi preservado.

### Situação atual

- Etapas 4, 6 e 7 concluídas.
- Etapa 8 concluída: revisão de consistência realizada e evidências consolidadas.
