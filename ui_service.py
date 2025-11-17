from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="UI Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
def root():
    return """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Microservices Demo - UI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .services-status {
            background: white;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        .service-status {
            display: inline-block;
            margin: 5px;
            padding: 8px 15px;
            border-radius: 20px;
            font-size: 14px;
            font-weight: bold;
        }
        .status-healthy {
            background: #10b981;
            color: white;
        }
        .status-down {
            background: #ef4444;
            color: white;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .card {
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        .card h2 {
            color: #667eea;
            margin-bottom: 15px;
            font-size: 1.5em;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        .form-group {
            margin-bottom: 15px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            color: #333;
            font-weight: 600;
        }
        input, select {
            width: 100%;
            padding: 10px;
            border: 2px solid #e5e7eb;
            border-radius: 8px;
            font-size: 14px;
            transition: border-color 0.3s;
        }
        input:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 25px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
            width: 100%;
            transition: transform 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        button:active {
            transform: translateY(0);
        }
        .result {
            margin-top: 15px;
            padding: 15px;
            border-radius: 8px;
            background: #f3f4f6;
            display: none;
            max-height: 300px;
            overflow-y: auto;
        }
        .result.show {
            display: block;
        }
        .result pre {
            margin: 0;
            white-space: pre-wrap;
            word-wrap: break-word;
            font-size: 12px;
        }
        .success {
            background: #d1fae5;
            border-left: 4px solid #10b981;
        }
        .error {
            background: #fee2e2;
            border-left: 4px solid #ef4444;
        }
        .list-item {
            background: #f9fafb;
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            border-left: 3px solid #667eea;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Microservices Demo</h1>

        <div class="services-status" id="services-status">
            <strong>Status dos Serviços:</strong>
            <div id="status-indicators">Carregando...</div>
        </div>

        <div class="grid">
            <div class="card">
                <h2>👤 Usuários</h2>
                <button onclick="listUsers()">Listar Usuários</button>
                <div id="users-result" class="result"></div>
            </div>

            <div class="card">
                <h2>🛒 Criar Pedido</h2>
                <div class="form-group">
                    <label>User ID:</label>
                    <input type="number" id="order-user-id" value="1">
                </div>
                <div class="form-group">
                    <label>Produto:</label>
                    <input type="text" id="product-name" value="Notebook">
                </div>
                <div class="form-group">
                    <label>Quantidade:</label>
                    <input type="number" id="quantity" value="1">
                </div>
                <div class="form-group">
                    <label>Preço:</label>
                    <input type="number" step="0.01" id="price" value="299.99">
                </div>
                <button onclick="createOrder()">Criar Pedido</button>
                <div id="order-result" class="result"></div>
            </div>

            <div class="card">
                <h2>📦 Pedidos</h2>
                <button onclick="listOrders()">Listar Todos Pedidos</button>
                <div id="orders-result" class="result"></div>
            </div>

            <div class="card">
                <h2>💰 Transações</h2>
                <button onclick="listTransactions()">Listar Transações</button>
                <div id="transactions-result" class="result"></div>
            </div>
        </div>
    </div>

    <script>
        const GATEWAY_URL = 'http://localhost:8000';

        async function checkServicesHealth() {
            try {
                const response = await fetch(`${GATEWAY_URL}/health`);
                const data = await response.json();

                const statusHtml = Object.entries(data.services).map(([name, status]) => {
                    const statusClass = status.status === 'healthy' ? 'status-healthy' : 'status-down';
                    return `<span class="service-status ${statusClass}">${name}: ${status.status}</span>`;
                }).join('');

                document.getElementById('status-indicators').innerHTML = statusHtml;
            } catch (error) {
                document.getElementById('status-indicators').innerHTML =
                    '<span class="service-status status-down">Gateway: down</span>';
            }
        }

        async function listUsers() {
            const resultDiv = document.getElementById('users-result');
            try {
                const response = await fetch(`${GATEWAY_URL}/api/users`);
                const data = await response.json();

                const usersHtml = data.users.map(user =>
                    `<div class="list-item">
                        <strong>ID:</strong> ${user.id} |
                        <strong>Nome:</strong> ${user.name} |
                        <strong>Saldo:</strong> R$ ${user.balance.toFixed(2)}
                    </div>`
                ).join('');

                resultDiv.className = 'result show success';
                resultDiv.innerHTML = usersHtml || '<em>Nenhum usuário encontrado</em>';
            } catch (error) {
                resultDiv.className = 'result show error';
                resultDiv.innerHTML = `<strong>Erro:</strong> ${error.message}`;
            }
        }

        async function createOrder() {
            const resultDiv = document.getElementById('order-result');
            const userId = document.getElementById('order-user-id').value;
            const productName = document.getElementById('product-name').value;
            const quantity = parseInt(document.getElementById('quantity').value);
            const price = parseFloat(document.getElementById('price').value);

            try {
                const response = await fetch(`${GATEWAY_URL}/api/orders`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        user_id: parseInt(userId),
                        items: [{
                            product_name: productName,
                            quantity: quantity,
                            price: price
                        }]
                    })
                });

                const data = await response.json();

                if (response.ok) {
                    resultDiv.className = 'result show success';
                    resultDiv.innerHTML = `
                        <strong>Pedido criado com sucesso!</strong><br>
                        <div class="list-item">
                            <strong>ID:</strong> ${data.id}<br>
                            <strong>Total:</strong> R$ ${data.total.toFixed(2)}<br>
                            <strong>Status:</strong> ${data.status}
                        </div>
                    `;
                } else {
                    throw new Error(data.detail || 'Erro ao criar pedido');
                }
            } catch (error) {
                resultDiv.className = 'result show error';
                resultDiv.innerHTML = `<strong>Erro:</strong> ${error.message}`;
            }
        }

        async function listOrders() {
            const resultDiv = document.getElementById('orders-result');
            try {
                const response = await fetch(`${GATEWAY_URL}/api/orders`);
                const data = await response.json();

                const ordersHtml = data.orders.map(order =>
                    `<div class="list-item">
                        <strong>ID:</strong> ${order.id} |
                        <strong>User:</strong> ${order.user_id} |
                        <strong>Total:</strong> R$ ${order.total.toFixed(2)} |
                        <strong>Status:</strong> ${order.status}
                    </div>`
                ).join('');

                resultDiv.className = 'result show success';
                resultDiv.innerHTML = ordersHtml || '<em>Nenhum pedido encontrado</em>';
            } catch (error) {
                resultDiv.className = 'result show error';
                resultDiv.innerHTML = `<strong>Erro:</strong> ${error.message}`;
            }
        }

        async function listTransactions() {
            const resultDiv = document.getElementById('transactions-result');
            try {
                const response = await fetch(`${GATEWAY_URL}/api/billing/transactions`);
                const data = await response.json();

                const transactionsHtml = data.transactions.map(tx =>
                    `<div class="list-item">
                        <strong>ID:</strong> ${tx.id} |
                        <strong>Order:</strong> ${tx.order_id} |
                        <strong>Valor:</strong> R$ ${tx.amount.toFixed(2)} |
                        <strong>Status:</strong> ${tx.status}
                    </div>`
                ).join('');

                resultDiv.className = 'result show success';
                resultDiv.innerHTML = transactionsHtml || '<em>Nenhuma transação encontrada</em>';
            } catch (error) {
                resultDiv.className = 'result show error';
                resultDiv.innerHTML = `<strong>Erro:</strong> ${error.message}`;
            }
        }

        checkServicesHealth();
        setInterval(checkServicesHealth, 5000);
    </script>
</body>
</html>
    """

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
