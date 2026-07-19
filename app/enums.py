from enum import Enum


class TreatmentSlotStatus(str, Enum):
    SCHEDULED = "Scheduled"
    COMPLETED = "Completed"
    MISSED = "Missed"


class DoseStatus(str, Enum):
    AVAILABLE = "Available"
    USED = "Used"
    EXPIRED = "Expired"


class InjectionValidationStatus(str, Enum):
    VALID = "Valid"
    DUPLICATE = "Duplicate"
    EARLY = "Early"
    LATE = "Late"
    EXPIRED_DOSE = "Expired Dose"


class AlertSeverity(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class AlertStatus(str, Enum):
    NEW = "New"
    ACKNOWLEDGED = "Acknowledged"
    RESOLVED = "Resolved"


class AlertType(str, Enum):
    DUPLICATE_INJECTION = "Duplicate Injection"
    HIGH_RISK_SYMPTOM = "High Risk Symptom"
    MULTIPLE_SYMPTOMS = "Multiple Symptoms"
    MISSED_CHECKIN = "Missed Check-In"
    EXPIRED_DOSE = "Expired Dose"