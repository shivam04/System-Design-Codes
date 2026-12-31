from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.rate_limiter import rate_limiter

@asynccontextmanager
async def lifespan(app: FastAPI):

    yield

    await rate_limiter.close()


app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def rate_limit_middleware(
    request: Request,
    call_next
):

    # Skip rate limiting for health check
    if request.url.path == "/health":
        return await call_next(request)

    # Ideally use authenticated user ID
    user_id = request.headers.get(
        "X-User-ID",
        request.client.host if request.client else "unknown"
    )

    result = await rate_limiter.check(user_id)

    headers = {
        "X-RateLimit-Limit": str(result["limit"]),
        "X-RateLimit-Remaining": str(result["remaining"]),
    }

    if not result["allowed"]:

        headers["Retry-After"] = str(
            result["retry_after"]
        )

        return JSONResponse(
            status_code=429,
            content={
                "error": "Too many requests",
                "message": "Rate limit exceeded",
                "retry_after": result["retry_after"]
            },
            headers=headers
        )

    response = await call_next(request)

    response.headers.update(headers)

    return response


@app.get("/health")
async def health():

    return {
        "status": "healthy"
    }


@app.get("/api/data")
async def get_data():

    return {
        "message": "Request successful"
    }


@app.get("/api/orders")
async def get_orders():

    return {
        "orders": [
            {"id": 1},
            {"id": 2}
        ]
    }