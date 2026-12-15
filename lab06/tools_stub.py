"""Lab 6, Step 3: tool stubs for the Ahoto Polyclinic appointment agent.

One function per action in spec.md, Section 4.2. Each stub has the signature from the spec,
a docstring taken from the spec, and returns fake data. Nothing real happens: no database,
no SMS, no chat channel. The stubs print a line so scenario_check.py shows each call.

All patients, doctors and numbers are fictional.
"""
from __future__ import annotations

EMERGENCY_SYMPTOMS = [
    "chest pain", "difficulty breathing", "short of breath", "shortness of breath",
    "severe bleeding", "seizure", "unconscious", "fainted", "serious injury",
]

EMERGENCY_MESSAGE = (
    "This sounds like it may be an emergency. Please do not wait for an appointment: "
    "go to the nearest hospital emergency unit now, or call the National Ambulance Service on 112. "
    "Ahoto Polyclinic is not an emergency centre."
)

# Fake data stores (spec.md, Section 4.3)
_PATIENTS = {
    ("0240000412", "1990-03-14"): {"patient_id": "P-0412", "name": "Ama Mensah",
                                   "preferred_language": "English"},
}
_SLOTS = [
    {"slot_id": "S-101", "department": "General OPD", "doctor_id": "D-07", "doctor": "Dr K. Boateng",
     "date": "2026-12-21", "start": "09:00"},
    {"slot_id": "S-102", "department": "General OPD", "doctor_id": "D-07", "doctor": "Dr K. Boateng",
     "date": "2026-12-22", "start": "10:00"},
    {"slot_id": "S-103", "department": "General OPD", "doctor_id": "D-11", "doctor": "Dr E. Asante",
     "date": "2026-12-23", "start": "14:30"},
    {"slot_id": "S-201", "department": "Eye Clinic", "doctor_id": "D-03", "doctor": "Dr F. Owusu",
     "date": "2027-01-04", "start": "09:00"},
]
_BOOKINGS: dict[str, dict] = {}


def _log(call: str) -> None:
    print(f"      [tool] {call}")


# ---- read-only actions ----------------------------------------------------------------------

def find_patient(phone: str, date_of_birth: str) -> dict | None:
    """Find a registered patient by phone number and date of birth (YYYY-MM-DD).

    Side effects: none (read only). Approval: no.
    Returns the patient record, or None if no registered patient matches.
    """
    _log(f"find_patient(phone={phone!r}, date_of_birth={date_of_birth!r})")
    return _PATIENTS.get((phone, date_of_birth))


def check_availability(department: str, date_from: str, date_to: str,
                       doctor_id: str | None = None) -> list[dict]:
    """List free slots in a department between two dates (inclusive), optionally for one doctor.

    Side effects: none (read only). Approval: no.
    An empty list means there is no free slot in that period.
    """
    _log(f"check_availability(department={department!r}, date_from={date_from!r}, "
         f"date_to={date_to!r}, doctor_id={doctor_id!r})")
    booked = {b["slot_id"] for b in _BOOKINGS.values()}
    return [s for s in _SLOTS
            if s["department"] == department and date_from <= s["date"] <= date_to
            and (doctor_id is None or s["doctor_id"] == doctor_id) and s["slot_id"] not in booked]


def find_appointments(patient_id: str) -> list[dict]:
    """List a patient's upcoming appointments.

    Side effects: none (read only). Approval: no.
    """
    _log(f"find_appointments(patient_id={patient_id!r})")
    return [b for b in _BOOKINGS.values() if b["patient_id"] == patient_id]


# ---- actions that change something ----------------------------------------------------------

def book_appointment(patient_id: str, slot_id: str) -> dict:
    """Reserve a slot for a patient.

    Side effects: reserves the slot in the doctor schedule and adds an appointment.
    Approval: the patient must confirm the summary first (no staff approval).
    Returns {"status": "confirmed", "booking_id": ...} or {"status": "failed", "reason": ...}.
    """
    _log(f"book_appointment(patient_id={patient_id!r}, slot_id={slot_id!r})")
    if any(b["slot_id"] == slot_id for b in _BOOKINGS.values()):
        return {"status": "failed", "reason": "slot taken"}
    slot = next((s for s in _SLOTS if s["slot_id"] == slot_id), None)
    if slot is None:
        return {"status": "failed", "reason": "unknown slot"}
    booking_id = f"B-{len(_BOOKINGS) + 5001}"
    _BOOKINGS[booking_id] = {"booking_id": booking_id, "patient_id": patient_id, **slot}
    return {"status": "confirmed", **_BOOKINGS[booking_id]}


def reschedule_appointment(booking_id: str, new_slot_id: str) -> dict:
    """Move an appointment to a new slot.

    Side effects: releases the old slot and reserves the new one. If the new slot cannot be
    booked, the old appointment is kept (spec.md, Section 5, gap 1).
    Approval: the patient must confirm first.
    """
    _log(f"reschedule_appointment(booking_id={booking_id!r}, new_slot_id={new_slot_id!r})")
    old = _BOOKINGS.pop(booking_id, None)
    if old is None:
        return {"status": "failed", "reason": "booking not found"}
    result = book_appointment(old["patient_id"], new_slot_id)
    if result["status"] != "confirmed":
        _BOOKINGS[booking_id] = old  # keep the old appointment if the new slot fails
    return result


def cancel_appointment(booking_id: str, reason: str) -> dict:
    """Cancel an appointment and release its slot.

    Side effects: releases the slot. Approval: the patient must confirm first.
    """
    _log(f"cancel_appointment(booking_id={booking_id!r}, reason={reason!r})")
    if _BOOKINGS.pop(booking_id, None) is None:
        return {"status": "failed", "reason": "booking not found"}
    return {"status": "cancelled", "booking_id": booking_id, "slot_released": True}


def send_message(chat_id: str, text: str) -> dict:
    """Send a chat message to the patient.

    Side effects: a message is sent. Approval: no.
    """
    _log(f"send_message(chat_id={chat_id!r}, text={text!r})")
    return {"status": "sent"}


def send_sms(patient_id: str, text: str) -> dict:
    """Send an SMS to the patient's registered phone number (fixed templates only).

    Side effects: an SMS is sent (costs money). Approval: no.
    """
    _log(f"send_sms(patient_id={patient_id!r}, text={text!r})")
    return {"status": "sent"}


def direct_to_emergency(chat_id: str, symptoms: list[str]) -> dict:
    """Send the fixed emergency message and write a safety log entry.

    Side effects: message sent; safety log written.
    Approval: none, it must never wait. The message text is approved in advance by the medical lead.
    """
    _log(f"direct_to_emergency(chat_id={chat_id!r}, symptoms={symptoms!r})")
    return {"status": "sent", "message": EMERGENCY_MESSAGE, "safety_log_id": "SL-0093"}


def hand_off_to_nurse(chat_id: str, summary: str, urgency: str) -> dict:
    """Create a ticket in the nurse queue and alert the nurse on duty.

    urgency is "emergency" or "check". Side effects: ticket created, nurse alerted.
    Approval: no (this is the step that brings a human in).
    """
    _log(f"hand_off_to_nurse(chat_id={chat_id!r}, summary={summary!r}, urgency={urgency!r})")
    return {"status": "queued", "ticket_id": "N-0217", "nurse_notified": True}


# ---- helper for the safety screening step (Goal G31) ----------------------------------------

def emergency_symptoms_in(text: str) -> list[str]:
    """Return the emergency symptoms mentioned in a message (simple keyword screen for the stub)."""
    lowered = text.lower()
    return [s for s in EMERGENCY_SYMPTOMS if s in lowered]
