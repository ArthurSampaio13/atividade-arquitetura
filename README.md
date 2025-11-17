# Simulação de Microserviços com FastAPI

Uma implementação de arquitetura de microserviços demonstrando comunicação entre serviços:
**UI → Gateway → Users → Orders → Billing**

## 🏗️ Arquitetura

```
┌─────────────┐
│  UI Service │ (8080)
└──────┬──────┘
       │
       v
┌─────────────┐
│   Gateway   │ (8000)
└──────┬──────┘
       │
       ├──────────────────────┬─────────────────┐
       v                      v                 v
┌─────────────┐      ┌─────────────┐   ┌─────────────┐
│   Users     │      │   Orders    │   │   Billing   │
│  Service    │◄─────┤  Service    │◄──┤  Service    │
└─────────────┘      └─────────────┘   └─────────────┘
   (8001)               (8002)              (8003)
```

## 📋 Serviços

### 1. **UI Service** (Porta 8080)
Interface web para interagir com todos os serviços através do Gateway.

### 2. **Gateway Service** (Porta 8000)
- Ponto único de entrada (API Gateway)
- Roteia requisições para os microserviços apropriados
- Monitora saúde dos serviços

### 3. **Users Service** (Porta 8001)
- Gerencia usuários e seus saldos
- Endpoints:
  - `GET /users` - Lista usuários
  - `GET /users/{id}` - Busca usuário
  - `POST /users` - Cria usuário
  - `PATCH /users/{id}` - Atualiza usuário

### 4. **Orders Service** (Porta 8002)
- Gerencia pedidos
- Valida usuário antes de criar pedido
- Chama Billing Service automaticamente
- Endpoints:
  - `GET /orders` - Lista pedidos
  - `GET /orders/{id}` - Busca pedido
  - `POST /orders` - Cria pedido
  - `GET /orders/user/{user_id}` - Pedidos de um usuário

### 5. **Billing Service** (Porta 8003)
- Processa pagamentos
- Valida saldo do usuário
- Debita valores
- Endpoints:
  - `GET /billing/transactions` - Lista transações
  - `GET /billing/transactions/{id}` - Busca transação
  - `POST /billing/process` - Processa pagamento

## 🚀 Como Executar

### Pré-requisitos
Este projeto usa [uv](https://docs.astral.sh/uv/) para gerenciamento de dependências.

Se você ainda não tem o `uv` instalado:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Instalação das Dependências
As dependências serão instaladas automaticamente pelo `uv` na primeira execução. Para instalar manualmente:
```bash
uv sync
```

### Opção 1: Script Automático (Linux/Mac)
```bash
chmod +x start_all.sh
./start_all.sh
```

### Opção 2: Manual
Abra 5 terminais diferentes e execute:

```bash
# Terminal 1 - Users Service
uv run python users_service.py

# Terminal 2 - Orders Service
uv run python orders_service.py

# Terminal 3 - Billing Service
uv run python billing_service.py

# Terminal 4 - Gateway
uv run python gateway_service.py

# Terminal 5 - UI
uv run python ui_service.py
```

## 🌐 Acessando a Aplicação

Após iniciar todos os serviços, acesse:
- **Interface Web**: http://localhost:8080
- **Gateway API**: http://localhost:8000
- **Documentação API (Gateway)**: http://localhost:8000/docs

## 🧪 Testando a Aplicação

### Via Interface Web
1. Acesse http://localhost:8080
2. Verifique o status dos serviços no topo
3. Use os botões para:
   - Listar usuários
   - Criar pedidos
   - Visualizar transações

### Via cURL/Postman

#### Listar usuários
```bash
curl http://localhost:8000/api/users
```

#### Criar pedido
```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "items": [
      {
        "product_name": "Notebook",
        "quantity": 1,
        "price": 299.99
      }
    ]
  }'
```

#### Verificar transações
```bash
curl http://localhost:8000/api/billing/transactions
```

## 🔄 Fluxo de Criação de Pedido

1. **UI** envia requisição para **Gateway**
2. **Gateway** roteia para **Orders Service**
3. **Orders Service** valida usuário no **Users Service**
4. **Orders Service** cria o pedido
5. **Orders Service** chama **Billing Service** para processar pagamento
6. **Billing Service** verifica saldo no **Users Service**
7. **Billing Service** debita o valor do usuário
8. Resposta retorna através da cadeia até a **UI**

## 📊 Dados Iniciais

### Usuários pré-cadastrados:
```json
[
  {
    "id": 1,
    "name": "João Silva",
    "email": "joao@example.com",
    "balance": 1000.0
  },
  {
    "id": 2,
    "name": "Maria Santos",
    "email": "maria@example.com",
    "balance": 500.0
  }
]
```

## 🛠️ Tecnologias

- **uv** - Gerenciador de pacotes Python moderno e extremamente rápido
- **FastAPI** - Framework web moderno e rápido
- **Uvicorn** - Servidor ASGI
- **httpx** - Cliente HTTP assíncrono
- **Pydantic** - Validação de dados

## 📝 Notas

- Todos os dados são armazenados em memória (reiniciar os serviços limpa os dados)
- Esta é uma simulação educacional, não use em produção
- Os serviços devem ser iniciados na ordem mostrada para evitar erros de conexão
