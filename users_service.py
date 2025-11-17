from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional

app = FastAPI(title="Users Service")

users_db: Dict[int, dict] = {
    1: {"id": 1, "name": "João Silva", "email": "joao@example.com", "balance": 1000.0},
    2: {"id": 2, "name": "Maria Santos", "email": "maria@example.com", "balance": 500.0},
}

class User(BaseModel):
    name: str
    email: str
    balance: float = 0.0

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    balance: Optional[float] = None

@app.get("/")
def root():
    return {"service": "users", "status": "running"}

@app.get("/users")
def get_users():
    return {"users": list(users_db.values())}

@app.get("/users/{user_id}")
def get_user(user_id: int):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return users_db[user_id]

@app.post("/users")
def create_user(user: User):
    user_id = max(users_db.keys()) + 1 if users_db else 1
    new_user = {"id": user_id, **user.dict()}
    users_db[user_id] = new_user
    return new_user

@app.patch("/users/{user_id}")
def update_user(user_id: int, user_update: UserUpdate):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")

    user_data = users_db[user_id]
    update_data = user_update.dict(exclude_unset=True)
    user_data.update(update_data)

    return user_data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
