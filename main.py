from fastapi import FastAPI
from services.database import init_db
from api.routes import router

app = FastAPI(title="SaaS AI Copilot", version="12.0 - Modular Production")

@app.on_event("startup")
def startup_event():
    init_db()

# دمج مسارات الـ API
app.include_router(router, prefix="/api/v1")