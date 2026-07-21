from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from app.models import (
    Alert,
    Dose,
    InjectionEvent,
    TreatmentSlot,
    TreatmentPlan,
    SymptomReport,
    CheckInEvent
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
            "message": "Multiple low-risk symptoms detected. Escalation required."
        }


    db.commit()

    return {
        "clinic_alert": False,
        "caregiver_alert": False,
        "message": "Symptoms recorded."
    }

def evaluate_checkin_compliance(
    db: Session,
    patient_id: int
):

    now = datetime.now(timezone.utc)
    print("NOW:", now)

    # Find the start of the current treatment week
    week_start = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    ) - timedelta(days=now.weekday())

    week_end = week_start.replace(
        hour=23,
        minute=59,
        second=59
    ) + timedelta(days=6)
    
    print("WEEK START:", week_start)
    print("WEEK END:", week_end)

    checkins = (
        db.query(CheckInEvent)
        .filter(
            CheckInEvent.patient_id == patient_id,
            CheckInEvent.timestamp >= week_start,
            CheckInEvent.timestamp <= week_end,
            CheckInEvent.completed == True
        )
        .all()
    )

    print("FOUND CHECKINS:", len(checkins))

    for checkin in checkins:
        print(
            "FOUND:",
            checkin.timestamp,
            checkin.completed
        )
    
    completed_checkins = [
        c for c in checkins
        if c.completed
    ]

    count = len(completed_checkins)


    if count == 1:

        create_alert(
            db,
            patient_id,
            AlertType.MISSED_CHECKIN,
            AlertSeverity.MEDIUM
        )

        db.commit()

        return {
            "caregiver_alert": True,
            "clinic_alert": False,
            "message": "One missed check-in detected. Caregiver notified."
        }


    elif count == 0:

        create_alert(
            db,
            patient_id,
            AlertType.MISSED_CHECKIN,
            AlertSeverity.HIGH
        )

        db.commit()

        return {
            "caregiver_alert": True,
            "clinic_alert": True,
            "message": "No check-ins completed. Caregiver and clinic notified."
        }

    return {
        "caregiver_alert": False,
        "clinic_alert": False,
        "message": "Check-in compliance acceptable"
    }

def create_checkin(
    db: Session,
    patient_id: int,
    symptoms_reported: bool
):

    checkin = CheckInEvent(
        patient_id=patient_id,
        timestamp=datetime.now(timezone.utc),
        completed=True,
        symptoms_reported=symptoms_reported
    )

    db.add(checkin)
    db.commit()
    db.refresh(checkin)

    return {
        "success": True,
        "message": "Check-in recorded"
    }

def load_demo_scenario(
    db: Session,
    patient_id: int,
    scenario: str
):
    db.query(CheckInEvent).filter(
        CheckInEvent.patient_id == patient_id
    ).delete()

    db.query(Alert).filter(
        Alert.patient_id == patient_id
    ).delete()

    db.commit()

    if scenario == "normal":

        db.add(CheckInEvent(
            patient_id=patient_id,
            timestamp=datetime.now(timezone.utc),
            completed=True,
            symptoms_reported=False
        ))

        db.add(CheckInEvent(
            patient_id=patient_id,
            timestamp=datetime.now(timezone.utc),
            completed=True,
            symptoms_reported=False
        ))

    elif scenario == "one_missed":

        db.add(CheckInEvent(
            patient_id=patient_id,
            timestamp=datetime.now(timezone.utc),
            completed=True,
            symptoms_reported=False
        ))

    elif scenario == "two_missed":

        # intentionally create no check-ins
        pass

    db.commit()

    return {
        "message": f"{scenario} scenario loaded"
    }

def get_active_alerts(db):

    alerts = db.query(Alert).all()

    for alert in alerts:

        alert.patient_name = (
            f"{alert.patient.first_name} "
            f"{alert.patient.last_name}"
        )

    return alerts