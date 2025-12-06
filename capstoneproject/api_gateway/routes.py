from fastapi import APIRouter, Request, Depends
import httpx
from auth import verify_token
from rate_limiter import rate_limit, LIMITS

router = APIRouter()

SERVICES = {
    "auth": "http://auth_service:8001",
    "books": "http://books_service:8002",
    "orders": "http://orders_service:8003",
    "reviews": "http://reviews_service:8004"
}

@router.api_route("/api/v1/{service}/{path:path}", methods=["GET","POST","PUT","PATCH","DELETE"])
async def proxy(service: str, path: str, request: Request, token: dict = Depends(verify_token)):
    if service not in SERVICES:
        return {"error": "Service not found"}

    user_role = token.get("role", "user")
    key = f"rate:{user_role}:{token.get('sub', 'anonymous')}"
    limit, period = LIMITS.get(user_role, LIMITS["authenticated"])
    rate_limit(key, limit, period)

    async with httpx.AsyncClient() as client:
        url = f"{SERVICES[service]}/{path}"
        req_body = await request.body()
        resp = await client.request(request.method, url, headers=request.headers, content=req_body)
        return resp.json()