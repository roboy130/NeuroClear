from fastapi import FastAPI

from app.database import engine
from app.models import Base
from app.database import SessionLocal
from sqlalchemy.orm import Session
from fastapi import Depends
from app.services import evaluate_checkin_compliance
from app.schemas import CheckInRequest
from app.services import create_checkin
from app.services import load_demo_scenario
from app.services import get_active_alerts
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request

from app.schemas import (
    InjectionRequest,
    SymptomRequest,
    AlertResponse
)

from app.services import (
    log_injection,
    evaluate_symptoms
)

app = FastAPI()

templates = Jinja2Templates(directory="app/templates")
from fastapi.staticfiles import StaticFiles

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "NeuroClear API is running"}

@app.post("/inject")
def inject(
    request: InjectionRequest,
    db: Session = Depends(get_db)
):

    result = log_injection(
        db,
        request.patient_id
    )

    return result

@app.post("/symptoms")
def submit_symptoms(
    request: SymptomRequest,
    db: Session = Depends(get_db)
):

    result = evaluate_symptoms(
        db,
        request.patient_id,
        request.symptoms
    )

    return result

@app.post("/checkins/evaluate/{patient_id}")
def evaluate_checkins(
    patient_id: int,
    db: Session = Depends(get_db)
):

    result = evaluate_checkin_compliance(
        db,
        patient_id
    )

    return result

@app.post("/checkins")
def submit_checkin(
    request: CheckInRequest,
    db: Session = Depends(get_db)
):

    result = create_checkin(
        db,
        request.patient_id,
        request.symptoms_reported
    )

    return result

@app.post("/demo/{patient_id}/{scenario}")
def demo(
    patient_id: int,
    scenario: str,
    db: Session = Depends(get_db)
):

    return load_demo_scenario(
        db,
        patient_id,
        scenario
    )

@app.get("/alerts", response_model=list[AlertResponse])
def alerts(
    db: Session = Depends(get_db)
):

    return get_active_alerts(db)


app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

@app.get("/patient", response_class=HTMLResponse)
def patient_page(request: Request):

    return templates.TemplateResponse(
        request,
        "patient.html",
        {
            "title": "NeuroClear Patient Portal"
        }
    )

@app.get("/clinic", response_class=HTMLResponse)
def patient_page(request: Request):

    return templates.TemplateResponse(
        request,
        "clinic.html",
        {
            "title": "NeuroClear Clinic Portal"
        }
    )