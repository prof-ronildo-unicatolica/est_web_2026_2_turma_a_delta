# Sistema de Reservas de Rede Hoteleira

Documentação técnica complementar do projeto acadêmico desenvolvido pela Equipe Delta, Turma A, na disciplina Estágio II em Desenvolvimento Web, período 2026.2.

O README.md original permanece preservado. Este documento apresenta a arquitetura, infraestrutura, implementação, segurança, execução, testes e evidências técnicas do sistema.

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Arquitetura](#2-arquitetura)
3. [Infraestrutura Docker](#3-infraestrutura-docker)
4. [Backend — Core Service](#4-backend--core-service)
5. [Frontend](#5-frontend)
6. [Configuração e execução](#6-configuração-e-execução)
7. [Testes e validações](#7-testes-e-validações)
8. [Segurança e limitações conhecidas](#8-segurança-e-limitações-conhecidas)
9. [Solução de problemas](#9-solução-de-problemas)

---

## 1. Visão geral

### 1.1 Objetivo

O sistema implementa uma plataforma de reservas para uma rede hoteleira.

Suas funcionalidades incluem:

- Cadastro e autenticação de usuários.
- Consulta de cidades e hotéis.
- Pesquisa e filtragem de hospedagens.
- Consulta de quartos e comodidades.
- Realização de reservas.
- Consulta e cancelamento de reservas.
- Administração do catálogo hoteleiro.

A solução utiliza uma arquitetura distribuída, persistência relacional, armazenamento documental e processamento assíncrono.

### 1.2 Contexto acadêmico

| Informação | Identificação |
|---|---|
| Disciplina | Estágio II em Desenvolvimento Web |
| Período | 2026.2 |
| Turma | A |
| Equipe | Delta |
| Branch padrão | `develop` |

### 1.3 Integrantes

Conforme o README original:

- Larissa Kelly da Silva Lopes
- Kayky Barbosa Maciel
- João Pedro de Melo Bezerra
- Jonas Miguel de Oliveira Costa
- Matheus Arruda Duarte Maia

### 1.4 Tecnologias

| Camada | Tecnologia |
|---|---|
| Backend | Python 3.11 e FastAPI |
| ORM | SQLAlchemy 2 |
| Banco relacional | PostgreSQL 18 |
| Migrações | Alembic |
| Banco documental | MongoDB 7 |
| Mensageria | RabbitMQ |
| Comunicação assíncrona | aio-pika |
| Validação | Pydantic v2 |
| Autenticação | JWT e bcrypt |
| Frontend | React 18 e Vite 6 |
| Roteamento | Implementação própria em React, baseada na History API |
| Estilização | Bootstrap 5.3 e CSS próprio |
| Mapas | Leaflet |
| Servidor web | Nginx unprivileged |
| Infraestrutura | Docker Compose |
| Testes backend | pytest |
| Testes frontend | Node.js Test Runner |
| Testes E2E | Playwright |
| Qualidade | Ruff e ESLint |
| Análise estática | SonarQube |

O pacote `react-router-dom` está declarado nas dependências, mas o código analisado utiliza o roteador próprio em `frontend/src/router/`, baseado na History API do navegador. Kafka não é utilizado. A mensageria do projeto utiliza RabbitMQ e o padrão Outbox transacional.

---

## 2. Arquitetura

O sistema utiliza uma arquitetura distribuída organizada em serviços e
componentes especializados:

- **Frontend:** interface web para clientes e administradores.
- **Core Service:** API REST desenvolvida com FastAPI.
- **PostgreSQL:** persistência dos dados transacionais.
- **MongoDB:** armazenamento de catálogo e registros de auditoria.
- **RabbitMQ:** mensageria para comunicação assíncrona.
- **Workers:** processamento de reservas, auditoria e sincronização.
- **Outbox Publisher:** publicação de eventos registrados na Outbox.


### 2.1. Comunicação assíncrona

O processamento assíncrono utiliza o padrão **Transactional Outbox**:

1. O Core Service registra a operação de negócio e o evento correspondente na Outbox.
2. O Outbox Publisher consulta os eventos pendentes.
3. Os eventos são publicados no RabbitMQ.
4. Os workers consumidores processam as mensagens de suas respectivas filas.
5. Os resultados são persistidos nos bancos de dados correspondentes.

Esse mecanismo reduz o risco de inconsistência entre a transação no PostgreSQL
e a publicação de mensagens.

O projeto utiliza RabbitMQ como mensageria. Kafka não faz parte da infraestrutura.


### 2.2. Persistência de dados

A infraestrutura utiliza dois bancos de dados com responsabilidades distintas.

**PostgreSQL**
- Banco relacional utilizado para os dados transacionais.
- Armazena entidades do domínio, como usuários, hotéis, quartos e reservas.
- Utiliza SQLAlchemy como camada de persistência.
- As alterações estruturais são gerenciadas pelo Alembic.

**MongoDB**
- Banco documental utilizado pelo catálogo e pelos registros de auditoria.
- É acessado pelo serviço por meio da configuração de conexão definida no ambiente.
- A inicialização prepara índices e dados necessários ao funcionamento da aplicação.

**RabbitMQ**
- Atua como intermediário de mensagens entre o serviço principal e os workers.
- Permite processar tarefas assíncronas sem manter todo o processamento dentro da requisição HTTP.


### 2.3. Workers e processamento

O projeto possui processos especializados para executar tarefas assíncronas:

| Worker | Responsabilidade |
|---|---|
| `reservation-worker` | Processamento das solicitações de reserva. |
| `audit-worker` | Processamento dos registros de auditoria. |
| `catalogo-sync-worker` | Sincronização dos dados do catálogo. |
| `outbox-publisher` | Publicação dos eventos pendentes da Outbox. |

Os processos consumidores utilizam o RabbitMQ para receber mensagens
e executar tarefas fora do ciclo principal das requisições HTTP.

A separação permite distribuir responsabilidades entre o serviço principal
e os processos de segundo plano.


---

## 3. Infraestrutura Docker

A infraestrutura é definida no arquivo `docker-compose.yml`.

| Serviço | Container | Porta publicada |
|---|---|---|
| PostgreSQL | `hotel-postgres` | `5432` |
| MongoDB | `hotel-mongo` | `27017` |
| RabbitMQ | `hotel-rabbitmq` | `5672`, `15672` |
| Core Service | `hotel-core-service` | `8000` |
| Reservation Worker | `hotel-reservation-worker` | Sem porta publicada |
| Audit Worker | `hotel-audit-worker` | Sem porta publicada |
| Catálogo Sync Worker | `hotel-catalogo-sync-worker` | Sem porta publicada |
| Outbox Publisher | `hotel-outbox-publisher` | Sem porta publicada |
| Frontend | `hotel-frontend` | `5173` |

As portas dos serviços correspondem às portas publicadas no ambiente Docker.
Os workers executam em segundo plano e não expõem portas HTTP próprias.


### 3.1. Rede, volumes e inicialização

A configuração do Compose define:

- **Rede:** `bigdata`, no modo `bridge`.
- **Volume `postgres_data`:** persistência dos dados do PostgreSQL.
- **Volume `mongo_data`:** persistência dos dados do MongoDB.
- **Reinicialização:** política `unless-stopped` para os serviços configurados.

PostgreSQL, MongoDB e RabbitMQ possuem verificações de saúde (*healthchecks*).
Os serviços dependentes utilizam essas condições para ordenar a inicialização
quando aplicável.

Os serviços de aplicação e os workers dependem dos serviços de infraestrutura
conforme as relações declaradas em `docker-compose.yml`.


---

## 4. Backend — Core Service

O backend está localizado em `services/core-service` e utiliza:

- **FastAPI:** criação da API REST.
- **SQLAlchemy 2:** mapeamento objeto-relacional.
- **Alembic:** controle de versões do esquema PostgreSQL.
- **Pydantic Settings:** gerenciamento das configurações.
- **Motor:** integração assíncrona com MongoDB.
- **RabbitMQ:** comunicação assíncrona entre serviços.

O serviço principal concentra as regras de negócio e disponibiliza
os endpoints utilizados pelo frontend e por integrações externas.

### 4.1. Inicialização da aplicação

O comando de inicialização do container executa as migrações do banco,
prepara os dados iniciais e inicia o servidor Uvicorn.


### 4.2. Endpoints da API

Todas as rotas abaixo utilizam o prefixo `/api/v1`.

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/health` | Verificação de saúde. |
| POST | `/auth/register` | Cadastro de usuário. |
| POST | `/auth/login` | Autenticação. |
| GET | `/auth/me` | Dados do usuário autenticado. |
| GET | `/auth/admin/verificacao` | Verificação de acesso administrativo. |
| GET | `/cidades` | Listagem de cidades. |
| POST | `/admin/cidades` | Cadastro de cidade. |
| PUT | `/admin/cidades/{cidade_id}` | Atualização de cidade. |
| DELETE | `/admin/cidades/{cidade_id}` | Remoção de cidade. |
| GET | `/comodidades` | Listagem de comodidades. |
| POST | `/admin/comodidades` | Cadastro de comodidade. |
| GET | `/hoteis` | Listagem de hotéis. |
| GET | `/hoteis/{hotel_id}` | Consulta de hotel. |
| POST | `/admin/hoteis` | Cadastro de hotel. |
| PUT | `/admin/hoteis/{hotel_id}` | Atualização de hotel. |
| DELETE | `/admin/hoteis/{hotel_id}` | Remoção de hotel. |
| GET | `/quartos` | Listagem de quartos. |
| POST | `/admin/quartos` | Cadastro de quarto. |
| POST | `/reservas` | Solicitação de reserva. |
| GET | `/reservas` | Listagem de reservas. |
| GET | `/reservas/{reserva_id}` | Consulta de reserva. |
| PATCH | `/reservas/{reserva_id}/cancelar` | Cancelamento de reserva. |

A documentação interativa da API é disponibilizada pelo FastAPI em `/docs`.
O documento OpenAPI é disponibilizado em `/api/v1/openapi.json`.


### 4.3. Modelos de dados

Os modelos SQLAlchemy identificados no projeto são:

| Modelo | Arquivo |
|---|---|
| `Usuario` | `usuario.py` |
| `Cidade` | `cidade.py` |
| `Hotel` | `hotel.py` |
| `Comodidade` | `comodidade.py` |
| `HotelComodidade` | `hotel_comodidade.py` |
| `Quarto` | `quarto.py` |
| `Reserva` | `reserva.py` |
| `Avaliacao` | `avaliacao.py` |
| `ServicoAdicional` | `servico_adicional.py` |
| `ReservaServico` | `reserva_servico.py` |
| `TarifaTemporada` | `tarifa_temporada.py` |
| `OutboxEvent` | `outbox_event.py` |

### 4.4. Migrações do banco

O histórico do Alembic contém quatro revisões encadeadas:

| Revisão | Descrição |
|---|---|
| `f51c62be188a` | Criação inicial do banco. |
| `a1b2c3d4e5f6` | Restrição de unicidade para nomes de cidades. |
| `f53573a65dc7` | Restrição contra sobreposição de reservas. |
| `6f6ed07a0a27` | Criação da tabela `outbox_events`. |

A revisão mais recente é `6f6ed07a0a27`.



### 4.5. Regras de negócio das reservas

A criação de reservas aplica as seguintes validações:

- O quarto informado deve existir.
- A quantidade de adultos e crianças respeita a capacidade do quarto.
- A data de check-out deve ser posterior à data de check-in.
- O usuário da reserva é obtido da autenticação, não do payload enviado pelo cliente.
- O valor total é calculado no servidor com base no preço da diária e no número de diárias.
- A reserva é criada inicialmente com status `Pendente`.

**Prevenção de conflitos**

A aplicação verifica conflitos antes de criar a reserva. O PostgreSQL também
possui a restrição `ex_reservas_quarto_periodo`, baseada em GiST e `btree_gist`,
para impedir períodos sobrepostos no mesmo quarto.

O intervalo utiliza a convenção `[)`: inclui o check-in e exclui o check-out.
Assim, uma reserva pode terminar no mesmo dia em que outra começa.
Reservas com status `Cancelada` não participam da restrição.

**Cancelamento**

- Tarifas `Nao Reembolsavel` aplicam multa igual ao valor total.
- Tarifas reembolsáveis respeitam a data limite calculada para dois dias antes do check-in.
- Após o prazo permitido, a multa corresponde ao valor total.
- O cancelamento altera o status para `Cancelada`, liberando o período do quarto.

A criação da reserva e seus eventos Outbox são confirmados na mesma transação
PostgreSQL. Em caso de falha, a transação é revertida.


### 4.6. Autenticação e autorização

O sistema utiliza autenticação baseada em JWT (JSON Web Token).

- O cadastro público cria usuários sem privilégios administrativos.
- As senhas são armazenadas utilizando hash bcrypt.
- O login valida as credenciais e retorna um token de acesso.
- As requisições protegidas utilizam o esquema HTTP Bearer.
- O token contém o identificador do usuário no campo `sub`.
- A validade padrão do token é de 60 minutos.
- O algoritmo de assinatura configurado é HS256.

**Controle de acesso**

O backend diferencia usuários autenticados e administradores.
As operações administrativas utilizam a dependência `get_current_admin`.
Usuários sem autorização recebem resposta HTTP 403.

### 4.7. Configurações e proteção de dados

As configurações são carregadas por Pydantic Settings a partir das variáveis
de ambiente e do arquivo `.env`.

Variáveis principais:

| Variável | Finalidade |
|---|---|
| `POSTGRES_PASSWORD` | Senha do PostgreSQL. |
| `MONGO_ROOT_PASSWORD` | Senha administrativa do MongoDB. |
| `MONGODB_URL` | Conexão com MongoDB. |
| `RABBITMQ_URL` | Conexão com RabbitMQ. |
| `JWT_SECRET_KEY` | Chave de assinatura dos tokens. |
| `CORS_ORIGINS` | Origens autorizadas pelo CORS. |

Credenciais e chaves secretas devem permanecer fora do controle de versão.
O arquivo `.env.example` serve como referência para configuração do ambiente.


## 5. Frontend

O frontend é uma aplicação React 18 construída com Vite 6.
A interface utiliza Bootstrap 5 e Leaflet, além de estilos próprios
definidos em `frontend/src/custom.css`.

### 5.1. Organização do código

| Diretório ou arquivo | Responsabilidade |
|---|---|
| `frontend/src/pages/` | Páginas públicas e do cliente. |
| `frontend/src/pages/admin/` | Páginas e estrutura administrativa. |
| `frontend/src/components/` | Componentes reutilizáveis da interface. |
| `frontend/src/components/auth/` | Campos e regras visuais de autenticação. |
| `frontend/src/auth/` | Contexto, estado e proteção da autenticação. |
| `frontend/src/api/` | Cliente HTTP, serviços e armazenamento do token. |
| `frontend/src/hooks/` | Hooks reutilizáveis. |
| `frontend/src/utils/` | Validação, formatação, catálogo e preços. |
| `frontend/src/router/` | Implementação própria de roteamento. |
| `frontend/src/custom.css` | Estilos personalizados. |

### 5.2. Rotas e controle de acesso

As rotas são declaradas em `frontend/src/App.jsx`.

| Caminho | Página ou módulo | Proteção |
|---|---|---|
| `/` | `HomePage` | Pública |
| `/login` | `LoginPage` | Pública |
| `/hoteis/:id` | `HotelDetailPage` | Pública |
| `/checkout` | `CheckoutPage` | Autenticação |
| `/reservas/:id` | `ReservaStatusPage` | Autenticação |
| `/minhas-reservas` | `MinhasReservasPage` | Autenticação |
| `/admin/*` | `AdminArea` | Administrador |

A área administrativa possui páginas para início, cidades e hotéis,
declaradas em `frontend/src/pages/AdminArea.jsx`.

O componente `RequireAuth` verifica a sessão e, quando necessário,
redireciona o visitante para o login. Nas rotas administrativas,
também verifica a propriedade `is_admin` e apresenta a página de acesso
negado para usuários sem privilégio administrativo.

### 5.3. Comunicação com a API

O cliente HTTP está em `frontend/src/api/http.js`.
A URL base utiliza `VITE_API_URL` quando configurada e, por padrão,
usa `/api/v1`.

O módulo implementa requisições GET, POST, PUT, PATCH e DELETE,
envio de JSON, parâmetros de consulta e tratamento de falhas de conexão.
As chamadas autenticadas enviam o token no cabeçalho `Authorization`,
com o esquema Bearer.

Os serviços estão organizados em `frontend/src/api/services.js`:

- `healthApi`: verificação de saúde da API.
- `authApi`: login, cadastro e consulta do usuário autenticado.
- `catalogoApi`: cidades, hotéis, quartos, tarifas, serviços e comodidades.
- `reservasApi`: criação, consulta, listagem e cancelamento de reservas.
- `adminApi`: operações administrativas de cidades e hotéis.

Respostas HTTP 401 em requisições autenticadas limpam o token e acionam
o tratamento de sessão expirada. Algumas consultas opcionais tratam
respostas 404, 405 e 501 como listas vazias.

### 5.4. Estado da autenticação

`AuthProvider` mantém o usuário e o estado de carregamento da sessão.
Quando existe token armazenado, consulta `/auth/me` para validar a sessão.

O módulo `tokenStore.js` gerencia o token no armazenamento local do navegador,
utilizando a chave `hotel.token`. O logout remove o token e limpa o usuário
do estado da aplicação.

### 5.5. Servidor web e publicação

O `frontend/Dockerfile` utiliza uma etapa Node.js para instalar dependências
e gerar o build Vite. A imagem final utiliza Nginx não privilegiado.

O Nginx escuta na porta 8080 do container:

- `/api/`: encaminha as requisições para `core-service:8000`.
- `/docs`: encaminha para a documentação do FastAPI.
- `/`: entrega os arquivos estáticos e direciona rotas da aplicação
  para `index.html`.

No Docker Compose, a porta 5173 do host é publicada para a porta 8080
do container.

### 5.6. Comandos disponíveis

Os scripts definidos em `frontend/package.json` incluem:

| Comando | Finalidade |
|---|---|
| `npm run dev` | Servidor de desenvolvimento Vite. |
| `npm run build` | Geração dos arquivos de produção. |
| `npm run lint` | Verificação estática com ESLint. |
| `npm run preview` | Pré-visualização do build. |
| `npm run test:unit` | Testes unitários com Node.js. |
| `npm run test:e2e` | Testes ponta a ponta com Playwright. |


## 6. Configuração e execução

### 6.1. Pré-requisitos

- Git e acesso ao repositório.
- Docker instalado e em execução.
- Docker Compose v2.
- GitHub Codespaces ou ambiente Linux compatível.

### 6.2. Configuração das variáveis de ambiente

Na raiz do projeto, crie o arquivo local de configuração:

- Execute o comando `cp .env.example .env`.
- Configure `POSTGRES_PASSWORD`, `MONGO_ROOT_PASSWORD`, `RABBITMQ_USER` e `RABBITMQ_PASSWORD`.
- Configure `JWT_SECRET_KEY`, `CORS_ORIGINS`, `MONGODB_URL` e `RABBITMQ_URL`.

O arquivo `.env` contém credenciais e não deve ser versionado. Utilize `.env.example` como referência, sem publicar valores secretos.

### 6.3. Inicialização dos serviços

Na raiz do repositório, valide a configuração e inicialize os serviços:

- `docker compose config --quiet`
- `docker compose up -d --build`
- `docker compose ps`

O serviço principal executa as migrações do banco relacional, prepara os dados iniciais do MongoDB e inicia a API FastAPI.

### 6.4. Endereços de acesso

| Recurso | Endereço local |
|---|---|
| Frontend | `http://localhost:5173` |
| Documentação da API pelo frontend | `http://localhost:5173/docs` |
| API Core Service | `http://localhost:8000` |
| Documentação direta da API | `http://localhost:8000/docs` |
| Health check | `http://localhost:8000/api/v1/health` |
| Painel RabbitMQ | `http://localhost:15672` |

No GitHub Codespaces, utilize a aba **Ports** para acessar os endereços encaminhados.

### 6.5. Encerramento

Para interromper os serviços sem remover os volumes persistentes:

- `docker compose down`

Os dados armazenados nos volumes nomeados são preservados. Evite `docker compose down -v` quando desejar manter os dados locais.


## 7. Testes e validações

Os resultados abaixo foram consolidados a partir dos relatórios armazenados em `evidencias/`. Os números são apresentados por etapa, pois as suítes e os ambientes de execução foram atualizados durante o desenvolvimento.

### 7.1. Testes automatizados do backend

| Etapa | Resultado | Evidência |
|---|---|---|
| Fase 4 | 62 testes aprovados; cobertura de 100% nos dois serviços avaliados | `evidencias/fase4/relatorio-cobertura.md` |
| Fase 5 | 62 testes aprovados; cobertura global de 71% | `evidencias/fase5/cobertura/relatorio.txt` |
| Fase 8 | 66 testes aprovados; cobertura global de 72% registrada na auditoria | `evidencias/fase8/03-pytest-final.txt` e `evidencias/auditoria-final/RELATORIO-FINAL.md` |

A suíte backend contempla testes de API, autenticação, schemas, serviços de hotel e catálogo, Outbox e reservas.

Entre os cenários de reserva verificados estão:

- Rejeição de checkout igual ou anterior ao check-in.
- Validação da quantidade de hóspedes e da capacidade do quarto.
- Cálculo do valor da reserva e das condições de cancelamento.
- Rejeição de quarto indisponível.
- Restrição de consulta e cancelamento de reservas de outros usuários.
- Cancelamento, incluindo regras de reembolso e multa.
- Publicação e reprocessamento de eventos da Outbox em caso de falha do RabbitMQ.

### 7.2. Qualidade estática do backend

O Ruff foi executado sobre o backend e concluiu com `All checks passed!`.

Foi registrado um aviso de configuração depreciada no `pyproject.toml`, referente à migração de opções do linter para a seção `lint`. O aviso não impediu a conclusão da verificação.

Evidência: `evidencias/fase8/03-ruff-final.txt`.

### 7.3. Testes e qualidade do frontend

A auditoria final registrou:

- 20 testes unitários aprovados.
- ESLint aprovado.
- Build de produção Vite aprovado.
- `npm audit --omit=dev` sem vulnerabilidades reportadas.

Evidências: `evidencias/fase7/RESUMO.md`, `evidencias/fase7/test-unit.log`, `evidencias/fase7/lint.log` e `evidencias/fase7/build.log`.

### 7.4. Testes ponta a ponta com Playwright

O relatório JUnit da fase 6 registra 10 testes aprovados, sem falhas, erros ou testes ignorados. A auditoria final também registra 10 testes E2E aprovados, abrangendo cadastro, login, administração, pesquisa, filtros, detalhes, checkout, reserva, consulta e cancelamento.

Evidência: `evidencias/fase6/junit/results.xml`.

A fase 7 possui um registro separado de tentativa E2E não executada, devido à ausência de variáveis obrigatórias no ambiente e à indisponibilidade da API e do frontend naquele momento. Esse registro não representa falha dos 10 testes documentados na fase 6.

### 7.5. Validação da infraestrutura e dos workers

A fase 8 registrou:

- Build do frontend e ESLint aprovados.
- Build e configuração do Docker Compose validados.
- Migrações Alembic aplicadas, com revisão `6f6ed07a0a27` identificada como head.
- PostgreSQL, MongoDB e RabbitMQ verificados.
- Workers de reserva, auditoria e publicação da Outbox inicializados.
- Recuperação dos serviços após reinicialização.

O teste de integração dos workers publicou três eventos da Outbox, confirmou o processamento da reserva e registrou `RESERVA_SOLICITADA`, `RESERVA_EM_FILA` e `PAGAMENTO_APROVADO` no MongoDB.

Esse cenário inseriu a reserva temporária e os eventos diretamente no PostgreSQL, seguindo o formato produzido pela API. Portanto, valida o processamento da Outbox e dos workers, mas não representa uma chamada HTTP ao endpoint de reservas.

Evidências: `evidencias/fase8/06-workers.txt`, `evidencias/fase8/09-teste-e2e-workers.txt` e `evidencias/fase8/09-recuperacao.txt`.

### 7.6. Concorrência e integridade das reservas

O teste de concorrência utilizou duas sessões PostgreSQL simultâneas. Uma inserção foi aceita e a outra rejeitada pela restrição de período, com limpeza dos registros temporários ao final.

A auditoria também verificou a existência da constraint `ex_reservas_quarto_periodo` na tabela real de reservas. O teste concorrente, entretanto, utilizou uma tabela temporária que reproduziu essa restrição, não sendo uma execução concorrente diretamente contra a tabela real.

Evidência: `evidencias/fase8/08-teste-concorrencia-postgres.txt`.

### 7.7. SonarQube

A análise registrada na fase 7 foi concluída com:

| Indicador | Resultado |
|---|---:|
| Quality Gate | OK |
| Bugs | 0 |
| Vulnerabilidades | 0 |
| Code Smells | 0 |
| Security Hotspots | 0 |
| Duplicação de código | 0,0% |
| Cobertura reportada ao SonarQube | 0,0% |

A cobertura de 0,0% no SonarQube ocorreu porque o relatório de cobertura não foi enviado à ferramenta. Esse indicador não substitui os resultados de cobertura obtidos pelo pytest.

Evidência: `evidencias/fase7/RESUMO.md`.



## 8. Segurança e limitações conhecidas

### 8.1. Proteção de credenciais

As credenciais de execução são mantidas no arquivo `.env`, que está incluído no `.gitignore`. O arquivo `.env.example` fornece a estrutura das variáveis necessárias sem substituir as credenciais locais. A auditoria também verificou que chaves privadas e certificados de execução não estavam versionados.

Os registros antigos de evidências contêm URLs de conexão do RabbitMQ com credenciais históricas. Segundo a auditoria, essas credenciais não correspondem às atuais. Ainda assim, logs de execução devem ser revisados antes de serem compartilhados publicamente.

### 8.2. Pontos de atenção de segurança

A auditoria identificou os seguintes itens que merecem evolução:

- **CORS:** a configuração permite qualquer origem junto com credenciais. Em produção, as origens devem ser restringidas aos domínios autorizados.
- **Containers:** as imagens do Core Service e do frontend não declaram usuário não privilegiado em suas configurações analisadas. Recomenda-se executar os processos com permissões mínimas.
- **Cabeçalhos HTTP:** a análise da configuração examinada não identificou cabeçalhos adicionais de segurança no proxy Nginx.
- **Dependências Python:** a auditoria automatizada de vulnerabilidades das dependências Python ficou pendente, pois as ferramentas previstas não estavam disponíveis no ambiente.
- **Metadados Poetry:** foram observados avisos de metadados depreciados. A validação `poetry check --lock` também não foi concluída naquele ambiente porque o arquivo `README.md` não estava disponível durante a instalação no container.

### 8.3. Limitações funcionais e de validação

- **Kafka:** não é utilizado pelo projeto. A mensageria implementada utiliza RabbitMQ e o padrão Outbox.
- **Sincronização de catálogo:** o worker correspondente existe na infraestrutura, mas a automação de sincronização não foi comprovada como ativa na auditoria.
- **Teste de concorrência:** a validação simultânea foi executada em uma tabela temporária que reproduziu a restrição de período. A constraint também foi verificada na tabela real, mas o teste concorrente não foi executado diretamente nela.
- **Integração dos workers:** o cenário de processamento inseriu dados temporários diretamente no PostgreSQL. Ele valida o fluxo da Outbox e dos workers, mas não substitui um teste HTTP completo de criação de reserva.
- **SonarQube:** a cobertura apresentada pela ferramenta foi de 0,0%, pois o relatório de cobertura não foi importado. Os resultados do pytest são apresentados separadamente.

Esses pontos representam ressalvas registradas na auditoria e não anulam os resultados dos testes descritos na seção anterior.

Evidência: `evidencias/auditoria-final/10-extras/07-avaliacao-seguranca.txt` e `evidencias/auditoria-final/RELATORIO-FINAL.md`.


## 9. Solução de problemas

### 9.1. Containers não iniciam

Verifique o estado dos serviços:

```bash
docker compose ps
```

Consulte os logs do serviço com problema:

```bash
docker compose logs --tail=100 core-service
```

Substitua `core-service` pelo nome do serviço desejado, conforme listado em `docker compose config --services`.

### 9.2. API indisponível

Confira se o container do Core Service está em execução e consulte seus logs:

```bash
docker compose logs -f core-service
```

Verifique também o endpoint de saúde em `http://localhost:8000/api/v1/health`. No GitHub Codespaces, utilize a URL encaminhada para a porta 8000.

### 9.3. Problemas de conexão com o banco de dados ou RabbitMQ

Confirme se PostgreSQL, MongoDB e RabbitMQ estão em execução:

```bash
docker compose ps postgres mongodb rabbitmq
```

Confira as variáveis de conexão no `.env` e compare seus nomes com o `.env.example`. Não compartilhe valores de senhas, tokens ou chaves nos registros de suporte.

### 9.4. Alterações não aparecem no frontend

Confira os logs do frontend:

```bash
docker compose logs --tail=100 frontend
```

Verifique se a porta 5173 está encaminhada no Codespaces e se o navegador está acessando a URL correspondente.

### 9.5. Reinicialização do ambiente

Para recriar os containers sem remover os volumes persistentes:

```bash
docker compose down
docker compose up -d --build
```

Atenção: não utilize `docker compose down -v` se precisar preservar os dados dos bancos.
