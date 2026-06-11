from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .api import beneficiaries, train, predict
from .db import init_db
from .auth_oauth import login_for_access_token

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="NGO Beneficiary Eligibility Analyzer", lifespan=lifespan)

# CORS – allow any origin (adjust in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(beneficiaries.router, prefix="/beneficiaries", tags=["Beneficiaries"])
app.include_router(train.router, prefix="/train", tags=["Model Training"])
app.include_router(predict.router, prefix="/predict", tags=["Prediction"])

# OAuth2 token endpoint
app.post("/auth/token")(login_for_access_token)

# Serve static assets for HTML/JS UI
app.mount("/static", StaticFiles(directory="app/static"), name="static")
