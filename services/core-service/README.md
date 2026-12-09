# Core Service - Backend (FastAPI + PostgreSQL + MongoDB)

Este diretório contém o **Core Service**, a API principal do Sistema de Reservas de Rede Hoteleira, desenvolvida em **FastAPI** (Python). 

O serviço implementa autenticação, catálogo hoteleiro, reservas e integração entre PostgreSQL, MongoDB e RabbitMQ.

---

## Tecnologias e Dependências

* **Framework Web**: [FastAPI](https://fastapi.tiangolo.com/) (assíncrono e de alto desempenho).
* **Banco de Dados Relacional**: PostgreSQL (gerenciado via SQLAlchemy ORM).
* **Versionamento de Banco**: Alembic (gerencia migrações e seeds).
* **Banco de Dados NoSQL**: MongoDB (acessado assincronamente através da biblioteca Motor).
* **Validação de Dados**: Pydantic e Pydantic Settings (carrega variáveis do `.env`).
* **Segurança/Criptografia**: passlib com bcrypt (para criptografar senhas).

---

## Como Executar o Backend Localmente

### 1. Pré-requisitos
Certifique-se de que os containers do banco de dados estejam rodando na raiz do projeto:
```bash
# Na raiz do monorepo:
docker compose up -d
```

### 2. Configurar o Arquivo de Variáveis (.env)
Na raiz do monorepo, copie `.env.example` para `.env`:

    cp .env.example .env

No Windows PowerShell: `Copy-Item .env.example .env`.

---

### 3. Instalação e Execução

A instalação local utiliza Poetry, conforme definido em `pyproject.toml` e `poetry.lock`.

---

1. **Instalar e Ativar Ambiente**:
   ```bash
   poetry config virtualenvs.in-project true
   poetry install
   poetry shell
   ```
2. **Rodar Migrações e Seeds (Alembic)**:
   ```bash
   poetry run alembic upgrade head
   ```
3. **Executar o Servidor**:
   ```bash
   poetry run uvicorn app.main:app --reload --port 8000
   ```

---

## Rotas Disponíveis

A documentação interativa está disponível em `http://localhost:8000/docs`. O documento OpenAPI pode ser acessado em `http://localhost:8000/api/v1/openapi.json`.

* `GET /`: rota raiz.
* `GET /api/v1/health`: verifica as conexões com PostgreSQL e MongoDB.
* `POST /api/v1/auth/register`: cadastro de usuário.
* `POST /api/v1/auth/login`: autenticação.
* `GET /api/v1/auth/me`: consulta o usuário autenticado.
* `GET /api/v1/auth/admin/verificacao`: verifica acesso administrativo.
* `GET /api/v1/cidades` e `GET /api/v1/comodidades`: consulta o catálogo.
* `GET /api/v1/hoteis` e `GET /api/v1/hoteis/{hotel_id}`: consulta hotéis.
* `GET /api/v1/quartos`: consulta quartos.
* `GET /api/v1/reservas` e `POST /api/v1/reservas`: consulta e solicita reservas.
* `GET /api/v1/reservas/{reserva_id}`: consulta uma reserva.
* `PATCH /api/v1/reservas/{reserva_id}/cancelar`: cancela uma reserva.

As operações administrativas de cidades, hotéis, comodidades e quartos estão disponíveis em `/api/v1/admin/` e exigem permissão de administrador.

---

## Estrutura de Diretórios

```text
├── alembic/                  # Configurações e scripts de migração do banco relacional
│   └── versions/             # Histórico de alterações e dados seeds estruturados
├── app/
│   ├── api/
│   │   └── v1/               # Rotas de autenticação, catálogo, reservas e saúde
│   ├── core/
│   │   ├── config.py         # Variáveis e configurações obtidas do .env
│   │   ├── database.py       # Gerenciamento de conexões com Postgres e MongoDB
│   │   └── seed_mongo.py     # Criação do usuário administrativo inicial no MongoDB
│   ├── models/               # Modelos ORM SQLAlchemy (relacionamento 1:1, 1:N, N:M)
│   ├── schemas/              # Schemas Pydantic
│   │   └── mongo/            # Schemas dos documentos MongoDB
│   ├── repositories/         # Acesso aos dados
│   │   └── mongo/            # Repositórios MongoDB
│   ├── services/             # Logica de negocio intermediaria
│   ├── workers/              # Workers de reservas, auditoria, Outbox e catálogo
│   └── main.py               # Inicializador do app FastAPI
├── tests/                    # Testes automatizados
├── pyproject.toml            # Arquivo de dependências do Poetry
└── requirements.txt          # Dependências legíveis para instalação via pip tradicional
```


## Autenticação — Sprint 2

A autenticação usa PostgreSQL + bcrypt + JWT.

Rotas:
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me` (Bearer)
- `GET /api/v1/auth/admin/verificacao` (Bearer + admin)

Fluxo:
1. `register` recebe `nome`, `email` e `senha`. O cadastro público define `is_admin=false`.
2. A senha é armazenada somente como `senha_hash` usando bcrypt.
3. `login` retorna `access_token`.
4. O frontend envia `Authorization: Bearer <access_token>`.
5. `get_current_user` valida o JWT e consulta o usuário no PostgreSQL.
6. `get_current_admin` bloqueia usuários que não possuem `is_admin=true`.

Antes de executar em produção, altere `JWT_SECRET_KEY`.
