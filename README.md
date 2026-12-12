# Estágio II em Desenvolvimento Web — Turma A · Equipe Delta

Repositório oficial da equipe **Delta** (Turma A) na disciplina de **Estágio II em Desenvolvimento Web** — 2026.2.

## Integrantes

- Larissa Kelly da Silva Lopes
- Kayky Barbosa Maciel
- João Pedro de Melo Bezerra
- Jonas Miguel de Oliveira Costa
- Matheus Arruda Duarte Maia

## Sobre o projeto

Sistema de Reservas de Rede Hoteleira desenvolvido com FastAPI, React, PostgreSQL, MongoDB e RabbitMQ.

O projeto possui autenticação de usuários, catálogo de hotéis, gerenciamento de quartos, solicitação e cancelamento de reservas, processamento assíncrono e auditoria.

A infraestrutura é executada com Docker Compose.

## Tecnologias

- **Backend:** Python, FastAPI, SQLAlchemy e Pydantic.
- **Frontend:** React, Vite e Bootstrap.
- **Banco relacional:** PostgreSQL.
- **Banco NoSQL:** MongoDB.
- **Mensageria:** RabbitMQ.
- **Migrações:** Alembic.
- **Testes:** pytest, Node.js e Playwright.
- **Infraestrutura:** Docker e Docker Compose.

A comunicação assíncrona utiliza RabbitMQ e o padrão Outbox. **Kafka não é utilizado neste projeto.**

## Começando

### Pré-requisitos

- Git
- Docker
- Docker Compose
- Navegador atualizado

### Instalação

Clone o repositório:

```bash
git clone https://github.com/prof-ronildo-unicatolica/est_web_2026_2_turma_a_delta.git
cd est_web_2026_2_turma_a_delta
```

Configure as variáveis de ambiente:

```bash
cp .env.example .env
```

No Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Revise o arquivo `.env` e preencha as variáveis obrigatórias com valores adequados ao seu ambiente. Não compartilhe credenciais ou chaves secretas.

Suba a infraestrutura:

```bash
docker compose up -d --build
```

Confira os containers:

```bash
docker compose ps
```

Verifique a saúde da API:

```bash
curl http://localhost:8000/api/v1/health
```

### Endereços locais

| Serviço | Endereço |
| :--- | :--- |
| Frontend | http://localhost:5173 |
| API | http://localhost:8000 |
| Swagger / OpenAPI | http://localhost:8000/docs |
| Especificação OpenAPI | http://localhost:8000/api/v1/openapi.json |
| Painel RabbitMQ | http://localhost:15672 |

As portas e os serviços dependem da configuração do Docker Compose e do arquivo `.env`.

## Arquitetura e processamento

O sistema utiliza PostgreSQL para os dados relacionais e MongoDB para documentos e registros auxiliares.

O RabbitMQ realiza a comunicação assíncrona entre os serviços e workers.

O padrão Outbox registra eventos no banco relacional para posterior publicação na mensageria, reduzindo o risco de inconsistência entre a persistência da operação e o envio dos eventos.

Os workers executam tarefas relacionadas a reservas, auditoria e sincronização do catálogo.

## Testes

Backend:

```bash
cd services/core-service
poetry run pytest
```

Frontend:

```bash
cd frontend
npm install
npm run test:unit
npm run lint
npm run build
```

Testes End-to-End:

```bash
cd frontend
npm run test:e2e
```

A execução dos testes E2E depende da disponibilidade da aplicação e da infraestrutura necessária.

## Fluxo de trabalho com Git

A branch de desenvolvimento da equipe é `develop`. A branch `main` é reservada para versões estáveis.

Regras:

1. Atualize sua branch `develop` antes de iniciar uma tarefa.
2. Crie uma branch específica a partir de `develop`.
3. Utilize nomes descritivos, como `feature/cadastro-hospede` ou `fix/validacao-cpf`.
4. Abra Pull Requests com destino à `develop`.
5. Solicite revisão de pelo menos um colega antes do merge.
6. Não faça commits diretamente na `main` ou na `develop`.

Exemplo:

```bash
git checkout develop
git pull origin develop
git checkout -b feature/minha-tarefa

git add caminho/do/arquivo
git commit -m "feat: descreve o que foi feito"
git push -u origin feature/minha-tarefa
```

## Documentação da disciplina

Plano de ensino, arquitetura, roadmap das sprints e guias de instalação:

https://github.com/prof-ronildo-unicatolica/estagio-desenvolvimento-web

Guia de primeiros passos:

https://github.com/prof-ronildo-unicatolica/estagio-desenvolvimento-web/blob/main/docs/04_guias_tutoriais/guia_primeiros_passos.md
