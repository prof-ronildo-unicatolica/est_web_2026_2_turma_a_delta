
========== README.md ==========
     1	# Estágio II em Desenvolvimento Web — Turma A · Equipe Delta
     2	
     3	Repositório oficial da equipe **Delta** (Turma A) na disciplina de **Estágio II em
     4	Desenvolvimento Web** — 2026.2.
     5	
     6	## Integrantes
     7	
     8	- Larissa Kelly da Silva Lopes
     9	- Kayky Barbosa Maciel
    10	- João Pedro de Melo Bezerra
    11	- Jonas Miguel de Oliveira Costa
    12	- Matheus Arruda Duarte Maia
    13	
    14	## Começando
    15	
    16	Este repositório **já vem com o projeto-base pronto**: backend em FastAPI, frontend em
    17	React e toda a infraestrutura (PostgreSQL, MongoDB, RabbitMQ) em Docker. Você não
    18	precisa criar a estrutura do zero — seu trabalho é evoluí-la a cada sprint.
    19	
    20	Para colocar tudo no ar:
    21	
    22	```bash
    23	# 1. Clone o repositório (o clone já cai na branch develop)
    24	git clone <url-ssh-deste-repositorio>
    25	cd <pasta-do-repositorio>
    26	
    27	# 2. Suba a stack completa (a primeira vez demora alguns minutos)
    28	docker compose up -d --build
    29	
    30	# 3. Confirme que a API respondeu
    31	curl http://localhost:8000/api/v1/health
    32	```
    33	
    34	| Serviço | Endereço |
    35	| :--- | :--- |
    36	| Frontend | http://localhost:5173 |
    37	| API + Swagger | http://localhost:8000/docs |
    38	| Painel do RabbitMQ | http://localhost:15672 |
    39	
    40	📖 **Passo a passo completo** — pré-requisitos de instalação, como rodar o backend fora
    41	do Docker, o que já vem pronto e solução de problemas comuns:
    42	[**Guia de Primeiros Passos**](https://github.com/prof-ronildo-unicatolica/estagio-desenvolvimento-web/blob/main/docs/04_guias_tutoriais/guia_primeiros_passos.md)
    43	
    44	## Fluxo de trabalho
    45	
    46	A branch padrão do repositório é a **`develop`** — é nela que o trabalho da equipe
    47	acontece. A `main` é reservada para versões estáveis e **não** recebe commits diretos.
    48	
    49	**Regras:**
    50	
    51	1. Trabalhe sempre a partir da `develop`, e nunca faça commit direto nela.
    52	2. Crie sua branch **a partir da `develop`**, com nome descritivo
    53	   (ex: `feature/cadastro-hospede`, `fix/validacao-cpf`).
    54	3. Abra o **Pull Request sempre com destino à `develop`** — nunca para a `main`.
    55	4. O PR precisa da revisão de pelo menos um colega antes do merge.
    56	
    57	
    58	
    59	```bash
    60	# 1. Garanta que sua develop local está atualizada
    61	git checkout develop
    62	git pull origin develop
    63	
    64	# 2. Crie sua branch a partir da develop
    65	git checkout -b feature/minha-tarefa
    66	
    67	
    68	git add .
    69	git commit -m "feat: descreve o que foi feito"
    70	git push -u origin feature/minha-tarefa
    71	
    72	
    73	
    74	## Documentação da disciplina
    75	
    76	Plano de ensino, arquitetura, roadmap das sprints e guias de instalação:
    77	https://github.com/prof-ronildo-unicatolica/estagio-desenvolvimento-web

CERCAS DE CODIGO:
22:```bash
32:```
59:```bash
TOTAL DE CERCAS:
3

========== frontend/README.md ==========
     1	# Frontend — Sistema de Reservas de Rede Hoteleira
     2	
     3	React 18 + Vite + Bootstrap 5. Sem dependências além das já listadas em `package.json`
     4	(o roteador é próprio, em `src/router`, com API parecida com a do react-router).
     5	
     6	```bash
     7	npm install
     8	npm run dev        # http://localhost:5173  (proxy /api -> http://localhost:8000)
     9	npm run build
    10	```
    11	
    12	Variáveis: `VITE_API_URL` (padrão `/api/v1`) e `VITE_PROXY_TARGET` (alvo do proxy no `npm run dev`).
    13	Com `docker compose up`, o nginx do container repassa `/api/` ao `core-service`.
    14	
    15	## Estrutura
    16	
    17	| Pasta | Responsabilidade |
    18	| :-- | :-- |
    19	| `src/api/http.js` | Cliente HTTP: baseURL, `Authorization: Bearer`, tratamento de 401 |
    20	| `src/api/services.js` | **Contrato de API** (todos os caminhos em um só lugar) |
    21	| `src/auth/` | Login/cadastro, token, guarda de rotas (cliente × admin) |
    22	| `src/router/` | Roteador (Router, Routes, Link, NavLink, hooks) |
    23	| `src/utils/pricing.js` | Cálculo de preço e prévia de multa (espelha `reserva_service`) |
    24	| `src/pages/` | Telas: Home, Detalhes, Checkout, Status/Voucher, Minhas Reservas, Login, Admin |
    25	
    26	## Rotas
    27	
    28	| Rota | Acesso |
    29	| :-- | :-- |
    30	| `/`, `/hoteis/:id`, `/login` | Público |
    31	| `/checkout`, `/reservas/:id`, `/minhas-reservas` | Cliente autenticado (JWT) |
    32	| `/admin/*` | JWT + `is_admin` (cliente vê 403) |
    33	
    34	## Endpoints esperados da API
    35	
    36	`POST /auth/register`, `POST /auth/login`, `GET /auth/me`, `GET /cidades`, `GET /hoteis`,
    37	`GET /hoteis/{id}`, `GET /busca`, `GET /hoteis/{id}/tarifas-temporada`, `GET /servicos-adicionais`,
    38	`GET /comodidades`, `POST /reservas` (202), `GET /reservas`, `GET /reservas/{id}`,
    39	`POST /reservas/{id}/cancelar`, e `POST|PUT|DELETE` em `/cidades` e `/hoteis` (admin).
    40	Se o backend usar outros nomes, altere só `src/api/services.js`.

CERCAS DE CODIGO:
6:```bash
10:```
TOTAL DE CERCAS:
2

========== services/core-service/README.md ==========
     1	# Core Service - Backend (FastAPI + PostgreSQL + MongoDB)
     2	
     3	Este diretório contém o **Core Service**, a API principal do Sistema de Reservas de Rede Hoteleira, desenvolvida em **FastAPI** (Python). 
     4	
     5	Atualmente, o projeto inclui uma estrutura de tutorial acadêmico que demonstra o acesso e a manipulação de dados em bancos relacional (PostgreSQL via SQLAlchemy e Alembic) e NoSQL (MongoDB via Motor).
     6	
     7	---
     8	
     9	## Tecnologias e Dependências
    10	
    11	* **Framework Web**: [FastAPI](https://fastapi.tiangolo.com/) (assíncrono e de alto desempenho).
    12	* **Banco de Dados Relacional**: PostgreSQL (gerenciado via SQLAlchemy ORM).
    13	* **Versionamento de Banco**: Alembic (gerencia migrações e seeds).
    14	* **Banco de Dados NoSQL**: MongoDB (acessado assincronamente através da biblioteca Motor).
    15	* **Validação de Dados**: Pydantic e Pydantic Settings (carrega variáveis do `.env`).
    16	* **Segurança/Criptografia**: passlib com bcrypt (para criptografar senhas).
    17	
    18	---
    19	
    20	## Como Executar o Backend Localmente
    21	
    22	### 1. Pré-requisitos
    23	Certifique-se de que os containers do banco de dados estejam rodando na raiz do projeto:
    24	```bash
    25	# Na raiz do monorepo:
    26	docker compose up -d
    27	```
    28	
    29	### 2. Configurar o Arquivo de Variáveis (.env)
    30	Duplique o arquivo de modelo `env_example` com o nome `.env`:
    31	* **Linux/macOS**: `cp env_example .env`
    32	* **Windows (PowerShell)**: `copy env_example .env`
    33	
    34	---
    35	
    36	### 3. Instalação e Execução
    37	
    38	#### Opção A: Com Virtualenv Padrão (`venv`)
    39	1. **Criar e Ativar Ambiente Virtual**:
    40	   * No Linux/macOS:
    41	     ```bash
    42	     python3 -m venv .venv
    43	     source .venv/bin/activate
    44	     ```
    45	   * No Windows (PowerShell):
    46	     ```powershell
    47	     python -m venv .venv
    48	     .venv\Scripts\Activate.ps1
    49	     ```
    50	2. **Instalar Dependências**:
    51	   ```bash
    52	   pip install --upgrade pip
    53	   pip install -r requirements.txt
    54	   ```
    55	3. **Rodar Migrações e Seeds (Alembic)**:
    56	   ```bash
    57	   alembic upgrade head
    58	   ```
    59	4. **Executar o Servidor**:
    60	   ```bash
    61	   uvicorn app.main:app --reload --port 8000
    62	   ```
    63	
    64	---
    65	
    66	#### Opção B: Com Poetry
    67	1. **Instalar e Ativar Ambiente**:
    68	   ```bash
    69	   poetry config virtualenvs.in-project true
    70	   poetry install
    71	   poetry shell
    72	   ```
    73	2. **Rodar Migrações e Seeds (Alembic)**:
    74	   ```bash
    75	   poetry run alembic upgrade head
    76	   ```
    77	3. **Executar o Servidor**:
    78	   ```bash
    79	   poetry run uvicorn app.main:app --reload --port 8000
    80	   ```
    81	
    82	---
    83	
    84	## Rotas Disponíveis (Endpoints)
    85	
    86	Após iniciar o servidor, acesse a documentação interativa oficial do Swagger em **`http://localhost:8000/docs`**.
    87	
    88	* **`GET /`**: Rota raiz de boas-vindas.
    89	* **`GET /api/v1/health`**: Verifica a saúde do sistema e testa ativamente a conexão com o Postgres e MongoDB.
    90	* **`GET /api/v1/sobre`**: Retorna dados de equipes e relacionamentos complexos do banco (Professor, Disciplina, Stacks, Tecnologias e Linguagens).
    91	
    92	---
    93	
    94	## Estrutura de Diretórios Interna
    95	
    96	```text
    97	├── alembic/                  # Configurações e scripts de migração do banco relacional
    98	│   └── versions/             # Histórico de alterações e dados seeds estruturados
    99	├── app/
   100	│   ├── api/
   101	│   │   └── v1/               # Controladores e Rotas da API (health e sobre)
   102	│   ├── core/
   103	│   │   ├── config.py         # Variáveis e configurações obtidas do .env
   104	│   │   ├── database.py       # Gerenciamento de conexões com Postgres e MongoDB
   105	│   │   └── seed_mongo.py     # Script de inicialização automática de usuários no MongoDB
   106	│   ├── models/               # Modelos ORM SQLAlchemy (relacionamento 1:1, 1:N, N:M)
   107	│   ├── schemas/              # Schemas Pydantic (validação de dados e Swagger)
   108	│   ├── repositories/         # Camada de abstracao de dados (queries SQL)
   109	│   ├── services/             # Logica de negocio intermediaria
   110	│   └── main.py               # Inicializador do app FastAPI e eventos de startup
   111	├── env_example               # Template visível de variáveis de ambiente para os alunos
   112	├── pyproject.toml            # Arquivo de dependências do Poetry
   113	└── requirements.txt          # Dependências legíveis para instalação via pip tradicional
   114	```
   115	
   116	
   117	## Autenticação — Sprint 2
   118	
   119	A autenticação usa PostgreSQL + bcrypt + JWT.
   120	
   121	Rotas:
   122	- `POST /api/v1/auth/register`
   123	- `POST /api/v1/auth/login`
   124	- `GET /api/v1/auth/me` (Bearer)
   125	- `GET /api/v1/auth/admin/verificacao` (Bearer + admin)
   126	
   127	Fluxo:
   128	1. `register` recebe `nome`, `email`, `senha` e opcionalmente `is_admin`.
   129	2. A senha é armazenada somente como `senha_hash` usando bcrypt.
   130	3. `login` retorna `access_token`.
   131	4. O frontend envia `Authorization: Bearer <access_token>`.
   132	5. `get_current_user` valida o JWT e consulta o usuário no PostgreSQL.
   133	6. `get_current_admin` bloqueia usuários que não possuem `is_admin=true`.
   134	
   135	Antes de executar em produção, altere `JWT_SECRET_KEY`.

CERCAS DE CODIGO:
24:```bash
27:```
41:     ```bash
44:     ```
46:     ```powershell
49:     ```
51:   ```bash
54:   ```
56:   ```bash
58:   ```
60:   ```bash
62:   ```
68:   ```bash
72:   ```
74:   ```bash
76:   ```
78:   ```bash
80:   ```
96:```text
114:```
TOTAL DE CERCAS:
20

========== REFERENCIAS A SERVICOS E PORTAS ==========
README.md:17:React e toda a infraestrutura (PostgreSQL, MongoDB, RabbitMQ) em Docker. Você não
README.md:31:curl http://localhost:8000/api/v1/health
README.md:36:| Frontend | http://localhost:5173 |
README.md:37:| API + Swagger | http://localhost:8000/docs |
README.md:38:| Painel do RabbitMQ | http://localhost:15672 |
frontend/README.md:8:npm run dev        # http://localhost:5173  (proxy /api -> http://localhost:8000)
services/core-service/README.md:1:# Core Service - Backend (FastAPI + PostgreSQL + MongoDB)
services/core-service/README.md:5:Atualmente, o projeto inclui uma estrutura de tutorial acadêmico que demonstra o acesso e a manipulação de dados em bancos relacional (PostgreSQL via SQLAlchemy e Alembic) e NoSQL (MongoDB via Motor).
services/core-service/README.md:12:* **Banco de Dados Relacional**: PostgreSQL (gerenciado via SQLAlchemy ORM).
services/core-service/README.md:14:* **Banco de Dados NoSQL**: MongoDB (acessado assincronamente através da biblioteca Motor).
services/core-service/README.md:86:Após iniciar o servidor, acesse a documentação interativa oficial do Swagger em **`http://localhost:8000/docs`**.
services/core-service/README.md:89:* **`GET /api/v1/health`**: Verifica a saúde do sistema e testa ativamente a conexão com o Postgres e MongoDB.
services/core-service/README.md:104:│   │   ├── database.py       # Gerenciamento de conexões com Postgres e MongoDB
services/core-service/README.md:105:│   │   └── seed_mongo.py     # Script de inicialização automática de usuários no MongoDB
services/core-service/README.md:119:A autenticação usa PostgreSQL + bcrypt + JWT.
services/core-service/README.md:132:5. `get_current_user` valida o JWT e consulta o usuário no PostgreSQL.

========== ESTADO DO GIT ==========
 M evidencias/fase6/junit/results.xml
 M frontend/e2e/cancelamento.spec.js
 M frontend/e2e/checkout.spec.js
 M frontend/e2e/consulta.spec.js
 M frontend/e2e/detalhes.spec.js
 M frontend/e2e/pesquisa.spec.js
 M frontend/e2e/reserva.spec.js
 M frontend/src/api/services.js
 M frontend/src/components/Counter.jsx
 M frontend/src/pages/CheckoutPage.jsx
?? =
?? evidencias/auditoria-final/
