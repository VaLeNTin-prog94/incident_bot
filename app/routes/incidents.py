from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app import crud, schemas

router = APIRouter(prefix="/incidents", tags=["Incidents"])
@router.post("/", response_model=schemas.IncidentRead)
async def create_incident(payload: schemas.IncidentCreate, session: AsyncSession = Depends(get_session)):
    incident = await crud.create_incident(session, payload.dict())
    return incident
@router.get("/", response_model=list[schemas.IncidentRead])
async def list_incidents(
    status: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    return await crud.get_incidents(session, status)

@router.patch("/{incident_id}", response_model=schemas.IncidentRead)
async def update_incident_status(incident_id: int, payload: schemas.IncidentUpdate, session: AsyncSession = Depends(get_session)):
    updated = await crud.update_incident_status(session, incident_id, payload.status)
    if not updated:
        raise HTTPException(status_code=404, detail="Incident not found")
    return updated