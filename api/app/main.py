from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.app.config import get_settings
from api.app.routes.account import router as account_router
from api.app.routes.billing import router as billing_router
from api.app.routes.documents import router as documents_router
from api.app.routes.usage import router as usage_router

app = FastAPI(title="Reading Shower API", version="0.1.0")
settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(documents_router)
app.include_router(account_router)
app.include_router(usage_router)
app.include_router(billing_router)
