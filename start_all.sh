#!/bin/bash

echo "🚀 Iniciando todos os microserviços..."
echo ""

GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}Iniciando Users Service na porta 8001...${NC}"
uv run python users_service.py &
USERS_PID=$!

sleep 1

echo -e "${BLUE}Iniciando Orders Service na porta 8002...${NC}"
uv run python orders_service.py &
ORDERS_PID=$!

sleep 1

echo -e "${BLUE}Iniciando Billing Service na porta 8003...${NC}"
uv run python billing_service.py &
BILLING_PID=$!

sleep 1

echo -e "${BLUE}Iniciando Gateway Service na porta 8000...${NC}"
uv run python gateway_service.py &
GATEWAY_PID=$!

sleep 1

echo -e "${BLUE}Iniciando UI Service na porta 8080...${NC}"
uv run python ui_service.py &
UI_PID=$!

sleep 2

echo ""
echo -e "${GREEN}✅ Todos os serviços foram iniciados!${NC}"
echo ""
echo "Serviços disponíveis:"
echo "  - UI Service:      http://localhost:8080"
echo "  - Gateway:         http://localhost:8000"
echo "  - Users Service:   http://localhost:8001"
echo "  - Orders Service:  http://localhost:8002"
echo "  - Billing Service: http://localhost:8003"
echo ""
echo "Pressione Ctrl+C para parar todos os serviços"

cleanup() {
    echo ""
    echo "🛑 Parando todos os serviços..."
    kill $USERS_PID $ORDERS_PID $BILLING_PID $GATEWAY_PID $UI_PID 2>/dev/null
    echo "✅ Serviços parados!"
    exit 0
}

trap cleanup SIGINT

wait
