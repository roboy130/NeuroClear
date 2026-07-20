from pydantic import BaseModel


class InjectionRequest(BaseModel):
    patient_id: int


class InjectionResponse(BaseModel):
    success: bool
    message: str


class Symptoms(BaseModel):
    patient_id: int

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
    patient_id: int
    alert_type: str
    severity: str
    status: str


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