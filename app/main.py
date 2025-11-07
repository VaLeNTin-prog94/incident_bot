from fastapi import FastAPI
from app.database import engine, Base
from app.routes import incidents
from app.logger import logger

app = FastAPI(title="Incident Tracker API")

@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized")

app.include_router(incidents.router)

@app.get("/")
async def root():
    return {"message": "Incident Tracker API is running 🚀"}
