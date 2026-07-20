from app.database import SessionLocal

from datetime import datetime, timezone
from app.models import (
    Patient,
    Caregiver,
    TreatmentPlan,
    TreatmentSlot,
    Shipment,
    Dose,
    CheckInEvent,
    Alert
)

db = SessionLocal()

print(f"Patients: {db.query(Patient).count()}")
print(f"Caregivers: {db.query(Caregiver).count()}")
print(f"Treatment Plans: {db.query(TreatmentPlan).count()}")
print(f"Treatment Slots: {db.query(TreatmentSlot).count()}")
print(f"Shipments: {db.query(Shipment).count()}")
print(f"Doses: {db.query(Dose).count()}")
print(f"Check-ins: {db.query(CheckInEvent).count()}")
print(f"Alerts: {db.query(Alert).count()}")

alert = db.query(Alert).first()

if alert:
    print(
        f"Alert Type: {alert.type}\n"
        f"Severity: {alert.severity}"
    )

patient = db.query(Patient).first()
print(
    f"Patient ID: {patient.id}, "
    f"Name: {patient.first_name} {patient.last_name}"
)

shipment = db.query(Shipment).first()
print(f"Shipment Lot: {shipment.lot_number}")

slot = db.query(TreatmentSlot).first()
print(
    f"First Slot:\n"
    f"  Scheduled: {slot.scheduled_date}\n"
    f"  Window: {slot.window_start} -> {slot.window_end}"
)

checkins = db.query(CheckInEvent).all()

print("\n--- Check-In Details ---")

for checkin in checkins:
    print(
        f"ID: {checkin.id}, "
        f"Patient: {checkin.patient_id}, "
        f"Timestamp: {checkin.timestamp}, "
        f"Completed: {checkin.completed}, "
        f"Symptoms: {checkin.symptoms_reported}"
    )

db.query(CheckInEvent).delete()
db.commit()

print("Existing check-ins deleted")

checkin = CheckInEvent(
    patient_id=1,
    timestamp=datetime.now(timezone.utc),
    completed=True,
    symptoms_reported=False
)

db.add(checkin)
db.commit()

db.close()