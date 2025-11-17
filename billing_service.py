from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict
from datetime import datetime
import httpx

app = FastAPI(title="Billing Service")

transactions_db: Dict[int, dict] = {}

class BillingRequest(BaseModel):
    order_id: int
    user_id: int
    amount: float

@app.get("/")
def root():
    return {"service": "billing", "status": "running"}

@app.get("/billing/transactions")
def get_transactions():
    return {"transactions": list(transactions_db.values())}

@app.get("/billing/transactions/{transaction_id}")
def get_transaction(transaction_id: int):
    if transaction_id not in transactions_db:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transactions_db[transaction_id]

@app.post("/billing/process")
async def process_billing(billing: BillingRequest):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"http://localhost:8001/users/{billing.user_id}")
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail="User not found")

            user_data = response.json()
            if user_data["balance"] < billing.amount:
                transaction_id = max(transactions_db.keys()) + 1 if transactions_db else 1
                transaction = {
                    "id": transaction_id,
                    "order_id": billing.order_id,
                    "user_id": billing.user_id,
                    "amount": billing.amount,
                    "status": "failed",
                    "reason": "Insufficient funds",
                    "created_at": datetime.now().isoformat()
                }
                transactions_db[transaction_id] = transaction
                raise HTTPException(status_code=402, detail="Insufficient funds")

            new_balance = user_data["balance"] - billing.amount
            update_response = await client.patch(
                f"http://localhost:8001/users/{billing.user_id}",
                json={"balance": new_balance}
            )

            if update_response.status_code == 200:
                transaction_id = max(transactions_db.keys()) + 1 if transactions_db else 1
                transaction = {
                    "id": transaction_id,
                    "order_id": billing.order_id,
                    "user_id": billing.user_id,
                    "amount": billing.amount,
                    "status": "success",
                    "previous_balance": user_data["balance"],
                    "new_balance": new_balance,
                    "created_at": datetime.now().isoformat()
                }
                transactions_db[transaction_id] = transaction
                return transaction
            else:
                raise HTTPException(status_code=500, detail="Failed to update user balance")

        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Users service unavailable")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
