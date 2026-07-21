# NeuroClear

A clinical monitoring platform designed to detect treatment adherence issues and symptom escalation.

## Overview

The platform allows patients to:

- Record treatment injections
- Complete weekly check-ins
- Report symptoms

The system automatically evaluates:

- Duplicate injections
- Missed check-ins
- High-risk symptoms
- Multiple low-risk symptoms

and generates alerts for clinical staff.

## Tech Stack

Backend:
- Python
- FastAPI
- SQLAlchemy
- SQLite

Frontend:
- HTML
- JavaScript
- CSS

## Features

### Patient Portal

- Injection logging
- Treatment window validation
- Symptom reporting
- Check-in tracking

### Clinic Dashboard

- Real-time alerts
- Patient identification
- Severity-based alert visualization

## Architecture

                 Patient Portal
                      |
                      |
                  FastAPI API
                      |
       -------------------------------
       |              |              |
   Services       Database       Alert System
                      |
                  PostgreSQL/SQLite
                      |
              Clinic Dashboard

## Demo Scenarios

### High-risk symptom

Patient reports:
- Confusion

Result:
- High severity alert generated
- Clinic notified
- Caregiver notified


