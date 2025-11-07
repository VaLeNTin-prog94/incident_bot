from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Incident


async def create_incident(session: AsyncSession, data: dict):
    incident = Incident(**data)
    session.add(incident)
    await session.commit()
    await session.refresh(incident)
    return incident


async def get_incidents(session: AsyncSession, status: str):
    query = select(Incident)
    if status:
        query = query.where(Incident.status == status)
    result = await session.execute(query)
    return result.scalars().all()


async def update_incident_status(session: AsyncSession, incident_id: int, status: str):
    incident = await session.get(Incident, incident_id)
    if incident is None:
        return None
    incident.status = status
    await session.commit()
    await session.refresh(incident)
    return incident
