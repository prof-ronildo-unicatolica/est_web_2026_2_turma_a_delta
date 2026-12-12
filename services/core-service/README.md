# Core Service — Backend

API principal do Sistema de Reservas de Rede Hoteleira, desenvolvida com FastAPI.

O serviço implementa autenticação, catálogo hoteleiro, reservas e integração com PostgreSQL, MongoDB e RabbitMQ.

## Tecnologias e dependências

- **FastAPI:** framework para construção da API.
- **SQLAlchemy:** ORM para persistência relacional.
- **PostgreSQL:** banco de dados relacional.
- **Alembic:** gerenciamento de migrações do banco relacional.
- **MongoDB:** armazenamento de documentos e dados auxiliares.
- **Motor:** acesso assíncrono ao MongoDB.
- **Pydantic:** validação e estruturação de dados.
- **Pydantic Settings:** carregamento de configurações.
- **Passlib e bcrypt:** hashing de senhas.
- **RabbitMQ:** mensageria para processamento assíncrono.

## Executar com Docker Compose

A partir da raiz do repositório, configure o arquivo `.env` utilizando `.env.example` como referência.

Depois execute:

```bash
docker compose up -d --build
```

Para verificar os serviços:

```bash
docker compose ps
```

A API estará disponível em:

- Swagger: http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

## Executar localmente

### Pré-requisitos

- Python compatível com a versão definida no projeto.
- Poetry.
- PostgreSQL.
- MongoDB.
- RabbitMQ.
- Arquivo `.env` configurado na raiz do monorepositório.

Os serviços de infraestrutura podem ser iniciados separadamente:

```bash
docker compose up -d postgres mongodb rabbitmq
```

### Instalação

Entre no diretório do backend:

```bash
cd services/core-service
cp ../../.env .env
```

Configure o ambiente virtual e instale as dependências:

```bash
poetry config virtualenvs.in-project true
poetry install
```

Execute as migrações:

```bash
poetry run alembic upgrade head
```

Inicie a API:

```bash
poetry run uvicorn app.main:app --reload --port 8000
```

As migrações do banco relacional são gerenciadas pelo Alembic.

Os dados iniciais são tratados pelos scripts de seed executados durante o ciclo de inicialização da aplicação. Portanto, os seeds não são gerenciados pelo Alembic.

## Inicialização e seeds

Durante o lifespan da aplicação, a inicialização executa operações relacionadas a:

- Criação de índices no MongoDB.
- Inicialização dos usuários auxiliares do MongoDB.
- Carga inicial do catálogo.

O catálogo inicial contempla cidades, hotéis e quartos.

O seed de usuários do MongoDB é independente da autenticação principal da API, que utiliza usuários armazenados no PostgreSQL.

## Rotas disponíveis

A documentação interativa está disponível em:

http://localhost:8000/docs

A especificação OpenAPI está disponível em:

http://localhost:8000/api/v1/openapi.json

### Saúde

- `GET /`
- `GET /api/v1/health`

### Autenticação

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `GET /api/v1/auth/admin/verificacao`

### Catálogo

- `GET /api/v1/cidades`
- `GET /api/v1/comodidades`
- `GET /api/v1/hoteis`
- `GET /api/v1/hoteis/{hotel_id}`
- `GET /api/v1/quartos`

### Reservas

- `GET /api/v1/reservas`
- `POST /api/v1/reservas`
- `GET /api/v1/reservas/{reserva_id}`
- `PATCH /api/v1/reservas/{reserva_id}/cancelar`

### Administração

As operações administrativas exigem autenticação e permissão de administrador.

Entre as operações implementadas estão:

- Criação, atualização e exclusão de cidades.
- Criação de comodidades.
- Criação, atualização e exclusão de hotéis.
- Criação de quartos.

Consulte o Swagger para verificar os métodos, parâmetros e schemas disponíveis.

## Autenticação e segurança

A autenticação principal utiliza PostgreSQL, bcrypt e JWT.

O fluxo funciona da seguinte maneira:

1. O cadastro recebe os dados do usuário.
2. O cadastro público define `is_admin=false`.
3. A senha é armazenada como hash utilizando bcrypt.
4. O login retorna um token de acesso JWT.
5. O frontend envia o token no cabeçalho `Authorization: Bearer`.
6. A API valida o token e consulta o usuário no PostgreSQL.
7. As rotas administrativas verificam a permissão do usuário.

A chave `JWT_SECRET_KEY` deve ser configurada com um valor seguro e exclusivo em cada ambiente.

Não utilize credenciais de desenvolvimento em produção.

## Mensageria e padrão Outbox

A integração assíncrona utiliza RabbitMQ.

O padrão Outbox registra eventos no PostgreSQL para que um publicador dedicado possa encaminhá-los às filas da mensageria.

Os workers processam tarefas relacionadas a:

- Solicitações e processamento de reservas.
- Auditoria.
- Sincronização do catálogo.

**Kafka não faz parte da infraestrutura deste projeto.**

## Estrutura de diretórios

```text
services/core-service/
├── alembic/
│   └── versions/
├── app/
│   ├── api/
│   │   └── v1/
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── mongo.py
│   │   ├── seed_catalogo.py
│   │   └── seed_mongo.py
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   ├── workers/
│   └── main.py
├── tests/
├── pyproject.toml
├── poetry.lock
└── requirements.txt
```

## Testes

Execute os testes automatizados a partir do diretório do backend:

```bash
poetry run pytest
```

Para verificar a qualidade do código com Ruff:

```bash
poetry run ruff check .
```

A disponibilidade de serviços externos pode ser necessária para testes de integração específicos.
