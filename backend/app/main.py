from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import config, has_llm
from .errors import install_error_handlers
from .routes import agent, analytics, github, linkedin, portfolios, resume

config.published_dir.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Portfolio Builder API", docs_url="/api/docs", redoc_url=None, openapi_url="/api/openapi.json")
install_error_handlers(app)

# The builder UI is the only origin allowed to call the main API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[config.client_origin],
    allow_methods=["GET", "POST", "PUT", "OPTIONS"],
    allow_headers=["*"],
)


# Published pages post analytics from their own origin, so that one route is open to any origin.
# Added after CORSMiddleware, so it runs first and answers /api/analytics preflights itself.
@app.middleware("http")
async def open_cors_for_analytics(request: Request, call_next):
    if not request.url.path.startswith("/api/analytics"):
        return await call_next(request)
    headers = {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }
    if request.method == "OPTIONS":
        return Response(status_code=204, headers=headers)
    response = await call_next(request)
    response.headers.update(headers)
    return response


@app.get("/api/health")
async def health():
    return {"ok": True, "aiEnabled": has_llm}


app.include_router(resume.router)
app.include_router(github.router)
app.include_router(linkedin.router)
app.include_router(agent.router)
app.include_router(portfolios.router)
app.include_router(analytics.router)

# Published portfolios are plain static files.
app.mount("/p", StaticFiles(directory=config.published_dir, html=True), name="published")
