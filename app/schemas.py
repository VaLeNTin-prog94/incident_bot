from datetime import datetime
from pydantic import BaseModel

class IncidentBase(BaseModel):
    description: str
    source: str

class IncidentCreate(IncidentBase):
    pass

class IncidentUpdate(BaseModel):
    status: str

class IncidentRead(IncidentBase):
    id: int
    status: str
    created_at: datetime

    class Config:
        orm_mode = True
