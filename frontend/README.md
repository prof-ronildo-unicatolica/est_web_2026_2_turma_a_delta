# Frontend — Sistema de Reservas de Rede Hoteleira

Interface web do Sistema de Reservas de Rede Hoteleira, desenvolvida com React 18, Vite e Bootstrap 5.

O frontend oferece funcionalidades de consulta ao catálogo, autenticação, reservas e administração.

A navegação utiliza um roteador próprio implementado em `src/router`.

O pacote `react-router-dom` está declarado nas dependências, mas não é utilizado pelo código atual do roteador.

## Tecnologias

- React 18.
- Vite.
- Bootstrap 5.
- JavaScript.
- Playwright para testes End-to-End.
- Node.js para execução dos testes unitários.

## Pré-requisitos

- Node.js.
- npm.
- Backend disponível em `http://localhost:8000`, ou URL configurada no ambiente.

## Instalação e execução

Instale as dependências:

```bash
npm install
```

Inicie o servidor de desenvolvimento:

```bash
npm run dev
```

Por padrão, o frontend estará disponível em:

http://localhost:5173

Execute a compilação de produção:

```bash
npm run build
```

Para visualizar a compilação:

```bash
npm run preview
```

## Variáveis de ambiente

As principais variáveis utilizadas são:

| Variável | Finalidade |
| :--- | :--- |
| `VITE_API_URL` | Prefixo da API utilizado pelo frontend. |
| `VITE_PROXY_TARGET` | Endereço do backend utilizado pelo proxy do Vite. |

O prefixo padrão da API é `/api/v1`.

Durante o desenvolvimento, o Vite utiliza o proxy configurado para encaminhar as requisições ao backend.

Na execução com Docker Compose, o frontend utiliza a configuração do container para encaminhar as requisições `/api/` ao `core-service`.

## Estrutura do projeto

| Diretório ou arquivo | Responsabilidade |
| :--- | :--- |
| `src/api/http.js` | Cliente HTTP, configuração de base URL e autenticação. |
| `src/api/services.js` | Centralização dos caminhos e serviços da API. |
| `src/auth/` | Autenticação, gerenciamento de token e controle de acesso. |
| `src/router/` | Implementação do roteador próprio. |
| `src/utils/pricing.js` | Cálculos de preços e prévia de multa. |
| `src/pages/` | Páginas da aplicação. |
| `src/styles/` | Estilos da interface. |
| `e2e/` | Testes End-to-End com Playwright. |
| `tests/` | Testes automatizados do frontend. |

## Rotas da aplicação

As rotas incluem:

| Rota | Acesso |
| :--- | :--- |
| `/` | Público |
| `/hoteis/:id` | Público |
| `/login` | Público |
| `/checkout` | Cliente autenticado |
| `/reservas/:id` | Cliente autenticado |
| `/minhas-reservas` | Cliente autenticado |
| `/admin/*` | Administrador |

As páginas administrativas exigem autenticação e permissão administrativa.

## Integração com a API

Todos os endpoints utilizam o prefixo `/api/v1`.

### Autenticação

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `GET /auth/admin/verificacao`

### Catálogo

- `GET /cidades`
- `GET /comodidades`
- `GET /hoteis`
- `GET /hoteis/{hotel_id}`
- `GET /quartos`

A consulta de hotéis aceita filtros como `cidade_id`, `estrelas_min` e `busca`, conforme os parâmetros implementados na API.

### Reservas

- `GET /reservas`
- `POST /reservas`
- `GET /reservas/{reserva_id}`
- `PATCH /reservas/{reserva_id}/cancelar`

### Administração

As operações administrativas exigem permissão de administrador.

- `POST /admin/cidades`
- `PUT /admin/cidades/{cidade_id}`
- `DELETE /admin/cidades/{cidade_id}`
- `POST /admin/comodidades`
- `POST /admin/hoteis`
- `PUT /admin/hoteis/{hotel_id}`
- `DELETE /admin/hoteis/{hotel_id}`
- `POST /admin/quartos`

Consulte a documentação OpenAPI do backend para conferir os parâmetros e formatos das requisições.

## Testes

Testes unitários:

```bash
npm run test:unit
```

Verificação de código:

```bash
npm run lint
```

Testes End-to-End:

```bash
npm run test:e2e
```

Os testes End-to-End dependem da aplicação e dos serviços necessários estarem disponíveis.

## Docker Compose

O frontend também pode ser executado pela infraestrutura do monorepositório:

```bash
docker compose up -d --build frontend
```

Para iniciar toda a aplicação:

```bash
docker compose up -d --build
```
