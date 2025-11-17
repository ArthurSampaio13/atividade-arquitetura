from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import httpx
from typing import Optional

app = FastAPI(title="API Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SERVICES = {
    "users": "http://localhost:8001",
    "orders": "http://localhost:8002",
    "billing": "http://localhost:8003",
}

@app.get("/")
def root():
    return {
        "service": "gateway",
        "status": "running",
        "available_services": list(SERVICES.keys())
    }

@app.get("/health")
async def health_check():
    health_status = {}

    async with httpx.AsyncClient() as client:
        for service_name, service_url in SERVICES.items():
            try:
                response = await client.get(f"{service_url}/", timeout=2.0)
                health_status[service_name] = {
                    "status": "healthy" if response.status_code == 200 else "unhealthy",
                    "response_time": response.elapsed.total_seconds()
                }
            except Exception as e:
                health_status[service_name] = {
                    "status": "down",
                    "error": str(e)
                }

    return {"gateway": "healthy", "services": health_status}

async def proxy_request(service_name: str, path: str, method: str, request: Request):
    if service_name not in SERVICES:
        raise HTTPException(status_code=404, detail=f"Service '{service_name}' not found")

    service_url = SERVICES[service_name]
    url = f"{service_url}{path}"

    async with httpx.AsyncClient() as client:
        try:
            body = None
            if method in ["POST", "PUT", "PATCH"]:
                body = await request.json() if await request.body() else None

            response = await client.request(
                method=method,
                url=url,
                json=body,
                timeout=10.0
            )

            return JSONResponse(
                content=response.json() if response.text else {},
                status_code=response.status_code
            )

        except httpx.RequestError as e:
            raise HTTPException(
                status_code=503,
                detail=f"Service '{service_name}' unavailable: {str(e)}"
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.api_route("/api/users/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def users_proxy(path: str, request: Request):
    return await proxy_request("users", f"/{path}", request.method, request)

@app.api_route("/api/users", methods=["GET", "POST"])
async def users_root_proxy(request: Request):
    return await proxy_request("users", "/users", request.method, request)

@app.api_route("/api/orders/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def orders_proxy(path: str, request: Request):
    return await proxy_request("orders", f"/{path}", request.method, request)

@app.api_route("/api/orders", methods=["GET", "POST"])
async def orders_root_proxy(request: Request):
    return await proxy_request("orders", "/orders", request.method, request)

@app.api_route("/api/billing/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def billing_proxy(path: str, request: Request):
    return await proxy_request("billing", f"/billing/{path}", request.method, request)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
