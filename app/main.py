from fastapi import FastAPI

from app.api.v1 import auth, shares, tasks

app = FastAPI(
    title="TaskFlow API",
    description="Сервис управления задачами с совместным доступом",
    version="1.0.0",
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(tasks.router, prefix="/api/v1")
app.include_router(shares.router, prefix="/api/v1")


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}