from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String
)

from sqlalchemy.orm import relationship
from app.database import Base
from app.enums import (
    TreatmentSlotStatus,
    DoseStatus,
    InjectionValidationStatus,
    AlertSeverity,
    AlertStatus,
    AlertType,
)


class Caregiver(Base):
    __tablename__ = "caregivers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    phone = Column(String)
    email = Column(String)


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String)
    last_name = Column(String)
    caregiver_id = Column(Integer, ForeignKey("caregivers.id"))
    status = Column(String)
    caregiver = relationship("Caregiver")

class TreatmentPlan(Base):
    __tablename__ = "treatment_plans"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    start_date = Column(Date)
    end_date = Column(Date)
    status = Column(String)

class TreatmentSlot(Base):
    __tablename__ = "treatment_slots"

    id = Column(Integer, primary_key=True)
    plan_id = Column(Integer, ForeignKey("treatment_plans.id"))
    scheduled_date = Column(Date)
    window_start = Column(DateTime)
    window_end = Column(DateTime)
    status = Column(
        Enum(TreatmentSlotStatus),
        default=TreatmentSlotStatus.SCHEDULED
    )

class Shipment(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    shipment_date = Column(Date)
    quantity = Column(Integer)
    lot_number = Column(String)
    expiration_date = Column(Date)
    confirmed_received = Column(Boolean)

class Dose(Base):
    __tablename__ = "doses"

    id = Column(Integer, primary_key=True)
    shipment_id = Column(Integer, ForeignKey("shipments.id"))
    status = Column(
        Enum(DoseStatus),
        default=DoseStatus.AVAILABLE
    )

class InjectionEvent(Base):
    __tablename__ = "injection_events"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    slot_id = Column(Integer, ForeignKey("treatment_slots.id"))
    dose_id = Column(Integer, ForeignKey("doses.id"))
    timestamp = Column(DateTime)
    validation_status = Column(
        Enum(InjectionValidationStatus)
    )

class SymptomReport(Base):
    __tablename__ = "symptom_reports"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    timestamp = Column(DateTime)
    risk_level = Column(String)
    headache = Column(Boolean)
    confusion = Column(Boolean)
    visual_changes = Column(Boolean)
    dizziness = Column(Boolean)
    weakness = Column(Boolean)
    gait_changes = Column(Boolean)
    nausea = Column(Boolean)

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    type = Column(Enum(AlertType))
    severity = Column(Enum(AlertSeverity))
    timestamp = Column(DateTime)
    patient = relationship("Patient")
    status = Column(
        Enum(AlertStatus),
        default=AlertStatus.NEW
    )
    created_at = Column(DateTime)
    resolved_at = Column(DateTime)

class CheckInEvent(Base):
    __tablename__ = "check_in_events"

    id = Column(Integer, primary_key=True)
    patient_id = Column(
        Integer,
        ForeignKey("patients.id")
    )
    
    timestamp = Column(DateTime)
    completed = Column(Boolean)
    symptoms_reported = Column(Boolean)
