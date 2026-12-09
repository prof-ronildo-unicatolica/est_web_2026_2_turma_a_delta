# Relatório final — Auditoria técnica

## 1. Identificação

- Projeto: Sistema de Reservas de Rede Hoteleira
- Repositório: est_web_2026_2_turma_a_delta
- Escopo: backend, frontend, infraestrutura, persistência, testes, documentação e segurança.
- Branch de auditoria: chore/auditoria-geral-evidencias
- Resultado: auditoria executada com ressalvas e pendências identificadas.

## 2. Arquitetura confirmada

- Backend: FastAPI.
- Frontend: React e Vite.
- Banco relacional: PostgreSQL.
- Banco NoSQL: MongoDB.
- Mensageria: RabbitMQ.
- Padrão de publicação: Outbox.
- Migrações: Alembic.
- Containers: Docker Compose.
- Kafka: não utilizado.

Foram identificados os serviços PostgreSQL, MongoDB, RabbitMQ, Core Service, frontend, Outbox Publisher, Reservation Worker e Audit Worker.

## 3. Resultados dos testes

### Backend
- Pytest: 66 testes aprovados.
- Cobertura total: 72%.
- Ruff: aprovado.
- Importação dos módulos principais: aprovada.
- Alembic: uma única revisão head.
- Avisos identificados: depreciação de BlockingPortal e crypt.

### Frontend
- npm ci: aprovado.
- ESLint: aprovado.
- Testes unitários: 20 aprovados.
- Build Vite: aprovado.
- npm audit --omit=dev: zero vulnerabilidades reportadas.

### Testes E2E
- Playwright: 10 testes aprovados.
- Os testes cobrem cadastro, login, administração, pesquisa, filtros, detalhes, checkout, reserva, consulta e cancelamento.
- Foram necessárias correções nos testes e na integração frontend para compatibilização com os dados e contratos atuais.

## 4. Testes funcionais da API

- Health check: HTTP 200.
- OpenAPI: disponível em /api/v1/openapi.json.
- Swagger: disponível em /docs.
- Cadastro público: HTTP 201.
- Login e consulta de perfil: aprovados.
- Consulta de quartos: aprovada.
- Criação de reserva: HTTP 201.
- Sobreposição de período: rejeitada com HTTP 409.
- Cancelamento: aprovado.
- Reutilização do período após cancelamento: aprovada.
- Períodos consecutivos: aceitos.
- Checkout igual ou anterior ao check-in: rejeitado com HTTP 422.
- Consulta de reserva persistida: aprovada em sessões independentes.

### Concorrência
Foi confirmada a existência da constraint PostgreSQL ex_reservas_quarto_periodo na tabela real de reservas. O teste concorrente foi executado em tabela temporária reproduzindo a mesma restrição, com uma inserção aceita e outra rejeitada. Não foi um teste concorrente diretamente contra a tabela real de produção.

### Rollback
Foi executada falha controlada após flush da reserva e inclusão parcial de eventos Outbox. O resultado confirmou rollback integral, sem reserva ou evento residual.

## 5. Infraestrutura e persistência

- Docker Compose validado.
- PostgreSQL, MongoDB e RabbitMQ saudáveis.
- API e frontend operacionais.
- Workers e Outbox Publisher em execução.
- Migração Alembic aplicada.
- Volumes persistentes identificados.
- Persistência PostgreSQL e MongoDB verificada após reinício.

Os workers apresentaram uma reinicialização durante a inicialização inicial, mas permaneceram em execução na verificação posterior.

## 6. Achados arquiteturais

### Sincronização do catálogo
O CatalogoSyncService e o repositório MongoDB existem, mas não foi encontrado fluxo ativo que invoque o serviço. O arquivo sync_catalogo_worker.py está vazio e não há worker de sincronização de catálogo no Docker Compose. A coleção catalogo_hoteis permaneceu vazia.

A sincronização automatizada do catálogo deve ser considerada não implementada/ativada no estado auditado.

### Mensageria
RabbitMQ utiliza filas duráveis, mensagens persistentes e publisher confirms. O Outbox Publisher processa eventos pendentes. Não foi encontrada utilização de Kafka.

## 7. Documentação

Os READMEs foram preservados e revisados.

Divergências encontradas:
- README principal contém placeholder para URL SSH e bloco de código sem fechamento.
- README frontend lista endpoints opcionais ausentes no OpenAPI, descreve rota de busca incorreta e método/status de cancelamento/cadastro divergentes.
- README do Core Service referencia env_example e endpoint /api/v1/sobre não encontrado.
- README do Core Service descreve is_admin como opcional no cadastro, mas o schema atual não aceita esse campo.

Os contratos efetivos foram conferidos no OpenAPI.

## 8. Segurança e dependências

Pontos aprovados:
- .env existe, é ignorado pelo Git e não está rastreado.
- Não foram encontrados arquivos de chave privada ou certificados rastreados.
- As dez credenciais antigas detectadas em logs não coincidem com a senha atual do RabbitMQ.
- npm audit --omit=dev não reportou vulnerabilidades.

Pendências:
- CORS permite qualquer origem com allow_credentials=True.
- Containers não declaram usuário não privilegiado.
- Auditoria automatizada das dependências Python não foi concluída.
- poetry check --lock falhou porque o README declarado no pyproject.toml não é copiado para o container antes da instalação.
- Metadados Poetry apresentam avisos de depreciação.
- Uma URL com credencial de teste foi identificada em tests/conftest.py; o valor não foi reproduzido neste relatório.

## 9. Arquivos e achados suspeitos

Foram identificados arquivos antigos ou sem referência aparente, incluindo backup SQL, arquivo .bak, componentes frontend antigos, teste isolado e worker de sincronização vazio.

Nenhum desses arquivos foi removido nesta auditoria.

O arquivo vazio "=" na raiz também foi preservado, sem alteração.

## 10. Alterações realizadas

Foram realizadas correções necessárias para os testes frontend:
- Ajustes nos testes E2E para os dados e fluxos reais.
- Ajuste no mapeamento de parâmetros da API frontend.
- Ajuste no carregamento e filtragem dos quartos no checkout.
- Correção do componente Counter.
- Atualização do resultado JUnit.

Os READMEs originais não foram reescritos. Não foram realizadas correções de segurança ou alterações de infraestrutura nesta auditoria.

## 11. Conclusão

O sistema apresentou funcionamento operacional, testes backend e frontend aprovados e fluxos essenciais de reserva verificados.

A auditoria não deve ser classificada como aprovação irrestrita. Permanecem pendências de segurança, documentação, configuração Poetry e sincronização do catálogo.

Resultado final: AUDITORIA CONCLUÍDA COM RESSALVAS.

A aprovação definitiva depende da avaliação das pendências e da revisão do Pull Request por outro integrante da equipe.
