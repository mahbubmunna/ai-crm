from fastapi import FastAPI
from app.api import webhooks

app = FastAPI(title="AI CRM")

app.include_router(webhooks.router, prefix="/api")
