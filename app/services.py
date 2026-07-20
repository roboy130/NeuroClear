from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models import (
    Alert,
    Dose,
    InjectionEvent,
    TreatmentSlot,
    TreatmentPlan,
    SymptomReport
)

from app.enums import (
    AlertType,
    AlertSeverity,
    AlertStatus,
    DoseStatus,
    TreatmentSlotStatus,
    InjectionValidationStatus
)

#creating an alert
def create_alert(
    db: Session,
    patient_id: int,
    alert_type: AlertType,
    severity: AlertSeverity
):

    alert = Alert(
        patient_id=patient_id,
        type=alert_type,
        severity=severity,
        status=AlertStatus.NEW,
        created_at=datetime.now(timezone.utc)
    )

    db.add(alert)
    db.commit()

    return alert

#find and creating an active treatment slot
def get_active_treatment_slot(
    db: Session,
    patient_id: int
):

    slot = (
        db.query(TreatmentSlot)
        .filter(
            TreatmentSlot.patient_id == patient_id
        )
        .order_by(TreatmentSlot.scheduled_date)
        .first()
    )
    
    return slot

#oldest dose valid first
def get_available_dose(
    db: Session,
    patient_id: int
):

    dose = (
        db.query(Dose)
        .filter(
            Dose.status == DoseStatus.AVAILABLE
        )
        .first()
    )

    return dose

#this is the injection event - what happens when patient clicks "log injection"
def log_injection(
    db: Session,
    patient_id: int
):

    def get_active_treatment_slot(
        db: Session,
        patient_id: int
):
        now = datetime.now(timezone.utc)

        return (
            db.query(TreatmentSlot)
            .join(TreatmentPlan)
            .filter(TreatmentPlan.patient_id == patient_id)
            .filter(TreatmentSlot.window_start <= now)
            .filter(TreatmentSlot.window_end >= now)
            .first()
        )
    
    slot = get_active_treatment_slot(db, patient_id)
    
    if not slot:

        return {
            "success": False,
            "message": "No active treatment slot found."
        }

    if slot.status == TreatmentSlotStatus.COMPLETED:

        create_alert(
            db,
            patient_id,
            AlertType.DUPLICATE_INJECTION,
            AlertSeverity.HIGH
        )

        return {
            "success": False,
            "message": "Duplicate injection blocked."
        }

    dose = get_available_dose(
        db,
        patient_id
    )

    if not dose:

        create_alert(
            db,
            patient_id,
            AlertType.EXPIRED_DOSE,
            AlertSeverity.HIGH
        )

        return {
            "success": False,
            "message": "No valid dose available."
        }

    injection = InjectionEvent(
        patient_id=patient_id,
        slot_id=slot.id,
        dose_id=dose.id,
        timestamp=datetime.now(timezone.utc),
        validation_status=InjectionValidationStatus.VALID
    )

    db.add(injection)

    slot.status = TreatmentSlotStatus.COMPLETED
    dose.status = DoseStatus.USED

    db.commit()

    return {
        "success": True,
        "message": "Injection successfully recorded."
    }

def has_high_risk_symptom(symptoms):

    return any(
        [
            symptoms.confusion,
            symptoms.visual_changes,
            symptoms.weakness,
            symptoms.gait_changes
        ]
    )

def count_low_risk_symptoms(symptoms):

    return sum(
        [
            symptoms.headache,
            symptoms.dizziness,
            symptoms.nausea
        ]
    )
def evaluate_symptoms(
    db: Session,
    patient_id: int,
    symptoms
):

    report = SymptomReport(
        patient_id=patient_id,
        timestamp=datetime.now(timezone.utc),
        headache=symptoms.headache,
        confusion=symptoms.confusion,
        visual_changes=symptoms.visual_changes,
        dizziness=symptoms.dizziness,
        weakness=symptoms.weakness,
        gait_changes=symptoms.gait_changes,
        nausea=symptoms.nausea
    )

    db.add(report)

    high_risk = has_high_risk_symptom(symptoms)

    low_risk_count = count_low_risk_symptoms(symptoms)

    if high_risk:

        create_alert(
            db,
            patient_id,
            AlertType.HIGH_RISK_SYMPTOM,
            AlertSeverity.HIGH
        )
        
        db.commit()
        
        return {
            "clinic_alert": True,
            "caregiver_alert": True,
            "message": "High-risk ARIA symptom detected. Escalation required."
        }
    
    elif low_risk_count >= 2:

        create_alert(
            db,
            patient_id,
            AlertType.MULTIPLE_SYMPTOMS,
            AlertSeverity.HIGH
        )
        
        db.commit()
        
        return {
            "clinic_alert": True,
            "caregiver_alert": True,
            "message": "Multiple low-risk symptoms detected. Escalation required"
        }


    db.commit()

    return {
        "clinic_alert": False,
        "caregiver_alert": False,
        "message": "Symptoms recorded."
    }
