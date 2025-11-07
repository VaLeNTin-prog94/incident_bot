import aiohttp
import os
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://api:8000")


async def create_incident(description: str, source: str = "operator"):
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{API_URL}/incidents/", json={"description": description, "source": source}) as resp:
            return await resp.json()

async def list_incidents(status: str | None = None):
    url = f"{API_URL}/incidents"
    if status:
        url += f"?status={status}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            return await resp.json()

async def update_incident(incident_id: int, status: str):
    async with aiohttp.ClientSession() as session:
        async with session.patch(f"{API_URL}/incidents/{incident_id}", json={"status": status}) as resp:
            return await resp.json()
