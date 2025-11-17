from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List
from datetime import datetime
import httpx

app = FastAPI(title="Orders Service")

orders_db: Dict[int, dict] = {}

class OrderItem(BaseModel):
    product_name: str
    quantity: int
    price: float

class Order(BaseModel):
    user_id: int
    items: List[OrderItem]

@app.get("/")
def root():
    return {"service": "orders", "status": "running"}

@app.get("/orders")
def get_orders():
    return {"orders": list(orders_db.values())}

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    return orders_db[order_id]

@app.get("/orders/user/{user_id}")
def get_user_orders(user_id: int):
    user_orders = [order for order in orders_db.values() if order["user_id"] == user_id]
    return {"orders": user_orders}

@app.post("/orders")
async def create_order(order: Order):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"http://localhost:8001/users/{order.user_id}")
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail="User not found")
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Users service unavailable")

    total = sum(item.quantity * item.price for item in order.items)

    order_id = max(orders_db.keys()) + 1 if orders_db else 1
    new_order = {
        "id": order_id,
        "user_id": order.user_id,
        "items": [item.dict() for item in order.items],
        "total": total,
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    orders_db[order_id] = new_order

    async with httpx.AsyncClient() as client:
        try:
            billing_response = await client.post(
                "http://localhost:8003/billing/process",
                json={"order_id": order_id, "user_id": order.user_id, "amount": total}
            )
            if billing_response.status_code == 200:
                new_order["status"] = "paid"
            else:
                new_order["status"] = "payment_failed"
        except httpx.RequestError:
            new_order["status"] = "payment_pending"

    return new_order

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
