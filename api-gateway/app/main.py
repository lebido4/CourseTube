from urllib.parse import urlencode

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings


app = FastAPI(title="API Gateway", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _target_url(base_url: str, path: str, query: str) -> str:
    url = f"{base_url.rstrip('/')}/{path.lstrip('/')}"
    if query:
        url = f"{url}?{query}"
    return url


def _forward_headers(request: Request) -> dict:
    excluded = {"host", "content-length"}
    return {key: value for key, value in request.headers.items() if key.lower() not in excluded}


async def proxy_request(request: Request, base_url: str, service_path: str) -> Response:
    query = urlencode(request.query_params.multi_items())
    url = _target_url(base_url, service_path, query)
    body = await request.body()

    async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
        upstream_response = await client.request(
            request.method,
            url,
            content=body,
            headers=_forward_headers(request),
        )

    excluded_headers = {"content-encoding", "transfer-encoding", "connection"}
    response_headers = {
        key: value
        for key, value in upstream_response.headers.items()
        if key.lower() not in excluded_headers
    }
    return Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        headers=response_headers,
        media_type=upstream_response.headers.get("content-type"),
    )


@app.api_route("/api/auth/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
async def auth_proxy(path: str, request: Request):
    return await proxy_request(request, settings.auth_service_url, f"auth/{path}")


@app.api_route("/api/users", methods=["GET", "POST", "PATCH", "DELETE"])
@app.api_route("/api/users/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
async def users_proxy(request: Request, path: str = ""):
    return await proxy_request(request, settings.auth_service_url, f"users/{path}")


@app.api_route("/api/categories", methods=["GET", "POST", "PATCH", "DELETE"])
@app.api_route("/api/categories/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
async def categories_proxy(request: Request, path: str = ""):
    return await proxy_request(request, settings.video_service_url, f"categories/{path}")


@app.api_route("/api/videos/{video_id}/likes", methods=["GET"])
async def likes_status_proxy(video_id: int, request: Request):
    return await proxy_request(request, settings.interaction_service_url, f"videos/{video_id}/likes")


@app.api_route("/api/videos/{video_id}/like", methods=["POST", "DELETE"])
async def likes_proxy(video_id: int, request: Request):
    return await proxy_request(request, settings.interaction_service_url, f"videos/{video_id}/like")


@app.api_route("/api/videos/{video_id}/comments", methods=["GET", "POST"])
async def video_comments_proxy(video_id: int, request: Request):
    return await proxy_request(
        request,
        settings.interaction_service_url,
        f"videos/{video_id}/comments",
    )


@app.api_route("/api/comments", methods=["GET"])
@app.api_route("/api/comments/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
async def comments_proxy(request: Request, path: str = ""):
    return await proxy_request(request, settings.interaction_service_url, f"comments/{path}")


@app.api_route("/api/videos", methods=["GET", "POST"])
@app.api_route("/api/videos/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
async def videos_proxy(request: Request, path: str = ""):
    return await proxy_request(request, settings.video_service_url, f"videos/{path}")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "api-gateway"}
