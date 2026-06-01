from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from services.database import init_db
from api.routes import router

app = FastAPI(title="SaaS AI Copilot", version="12.0 - Production")

# إضافة إعدادات الـ CORS للسماح للمتصفح بتبادل البيانات مع السحابة
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # السماح لأي واجهة أو متصفح بالاتصال بالسيرفر
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()

# مسار رئيسي يوجه أي زائر للرابط الأساسي مباشرة إلى لوحة Swagger
@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

# دمج مسارات الـ API
app.include_router(router, prefix="/api/v1")