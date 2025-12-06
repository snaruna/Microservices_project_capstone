from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import router
from utils import health_check

app = FastAPI(title="API Gateway", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.get("/health")
def health():
    return health_check()