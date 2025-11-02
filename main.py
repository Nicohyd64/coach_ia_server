from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.v1.health import router as health_router
from api.v1.chat import router as chat_router
from api.v1.plan import router as plan_router
from core.config import settings

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Bienvenue sur le serveur Coach IA 🚀"}

# On branche les routes
app.include_router(health_router)
app.include_router(chat_router)
app.include_router(plan_router)