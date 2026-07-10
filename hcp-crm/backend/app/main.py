from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import interactions, hcps, chat

app = FastAPI(title="HCP CRM API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interactions.router, prefix="/api/interactions", tags=["interactions"])
app.include_router(hcps.router, prefix="/api/hcps", tags=["hcps"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])


@app.get("/")
def root():
    return {"status": "ok", "service": "HCP CRM API", "test": "ARCHIE"}
