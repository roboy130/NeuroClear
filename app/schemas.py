from pydantic import BaseModel
from datetime import datetime


class InjectionRequest(BaseModel):
    patient_id: int


class InjectionResponse(BaseModel):
    success: bool
    message: str


class Symptoms(BaseModel):
    headache: bool = False
    confusion: bool = False
    visual_changes: bool = False
    dizziness: bool = False
    weakness: bool = False
    gait_changes: bool = False
    nausea: bool = False


class SymptomResponse(BaseModel):
    clinic_alert: bool
    caregiver_alert: bool
    message: str



class AlertResponse(BaseModel):

    id: int
    patient_name: str
    type: str
    severity: str
    status: str
    resolved_at: datetime | None
    patient_id: int
    timestamp: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True

class DashboardResponse(BaseModel):
    patient_name: str
    next_injection: str
    doses_remaining: int
    active_alerts: int

class SymptomRequest(BaseModel):
    patient_id: int
    symptoms: Symptoms

class CheckInRequest(BaseModel):
    patient_id: int
    symptoms_reported: bool = False