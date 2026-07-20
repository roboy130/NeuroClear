from datetime import date, datetime, timedelta, timezone
from app.database import SessionLocal

from app.models import (
    Patient,
    Caregiver,
    TreatmentPlan,
    TreatmentSlot,
    Shipment,
    Dose,
    CheckInEvent
)

from app.enums import (
    TreatmentSlotStatus,
    DoseStatus
)

from app.database import engine
from app.models import Base

Base.metadata.create_all(bind=engine)

db = SessionLocal()

#preventing duplicates
existing_patient = (
    db.query(Patient)
    .filter(Patient.first_name == "Robert")
    .first()
)

if existing_patient:
    print("Database already seeded.")
    db.close()
    exit()

#Adding demo caregiver info
caregiver = Caregiver(
    name="Jane Smith",
    phone="410-555-5555",
    email="janesmith@gmail.com"
)

db.add(caregiver)
db.commit()
db.refresh(caregiver)

#Adding demo patient info
patient = Patient(
    first_name="Robert",
    last_name="Langdon",
    caregiver_id=caregiver.id,
    status="Active"
)

db.add(patient)
db.commit()
db.refresh(patient)

#sample treatment plan
today = date.today()

plan = TreatmentPlan(
    patient_id=patient.id,
    start_date=today,
    end_date=today + timedelta(days=18 * 30),
    status="Active"
)

db.add(plan)
db.commit()
db.refresh(plan)

from datetime import date, datetime, time, timedelta

today = date.today()

# Creating a 2 day window beginning with Monday of the current week
start_monday = today - timedelta(days=today.weekday())

for week in range(4):

    monday = start_monday + timedelta(days=week * 7)
    thursday = monday + timedelta(days=3)

    #create the Monday slot
    monday_slot = TreatmentSlot(
        plan_id=plan.id,
        scheduled_date=monday,
        window_start=datetime.combine(monday, time.min),
        window_end=datetime.combine(
            monday + timedelta(days=1),
            time.max
        ),
        status=TreatmentSlotStatus.SCHEDULED
    )

    db.add(monday_slot)

    #Create the Thursday slot
    thursday_slot = TreatmentSlot(
        plan_id=plan.id,
        scheduled_date=thursday,
        window_start=datetime.combine(thursday, time.min),
        window_end=datetime.combine(
            thursday + timedelta(days=1),
            time.max
        ),
        status=TreatmentSlotStatus.SCHEDULED
    )

    db.add(thursday_slot)

db.commit()

#Creating sample shipment
shipment = Shipment(
    patient_id=patient.id,
    shipment_date=datetime.now(timezone.utc),
    quantity=10,
    lot_number="LCM-2026-001",
    expiration_date=datetime.now(timezone.utc) + timedelta(days=180)
)

db.add(shipment)
db.commit()
db.refresh(shipment)

#Creating doses
for i in range(10):

    dose = Dose(
        shipment_id=shipment.id,
        status=DoseStatus.AVAILABLE
    )

    db.add(dose)

db.commit()

#Creating check-in event
checkin = CheckInEvent(
    patient_id=patient.id,
    timestamp=datetime.now(timezone.utc),
    completed=True,
    symptoms_reported=False
)

db.add(checkin)
db.commit()

db.close()