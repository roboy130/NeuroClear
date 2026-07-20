from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models import (
    Alert,
    Dose,
    InjectionEvent,
    TreatmentSlot,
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

    slot = get_active_treatment_slot(
        db,
        patient_id
    )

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

