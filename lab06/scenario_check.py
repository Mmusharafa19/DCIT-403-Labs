"""Lab 6, Step 3: walk through a scenario from spec.md by calling the tool stubs in order.

    python lab06/scenario_check.py        # Scenario 1: normal booking
    python lab06/scenario_check.py 2      # Scenario 2: patient mentions chest pain

No model is called. Patient replies are scripted, so the run is the same every time. Each line
shows the step number and type (Goal, Action, Percept, Other) from spec.md, Section 3.
"""
import sys

import tools_stub as t

sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows console safety
CHAT = "chat-7731"
step_no = 0


def step(kind: str, text: str) -> None:
    global step_no
    step_no += 1
    print(f"{step_no:>2}. {kind:<7} {text}")


def scenario_1() -> None:
    print("Scenario 1: Normal booking (goal G1)\n")
    msg = "I'd like to see a doctor about my back pain next week."
    step("Percept", f"Patient message received: {msg!r}")

    found = t.emergency_symptoms_in(msg)
    step("Goal", f"G31 Emergency symptoms recognised -> none found {found}, continue")
    assert not found, "Scenario 1 message should not contain an emergency symptom"

    step("Goal", "G11 Patient identified")
    step("Action", "Ask for phone number and date of birth")
    t.send_message(CHAT, "Please send your phone number and date of birth.")
    step("Percept", "Patient replies: 0240000412, 14 March 1990")
    step("Action", "Look up the patient")
    patient = t.find_patient("0240000412", "1990-03-14")
    step("Percept", f"Patient record returned: {patient}")
    assert patient is not None, "Variation V1.1 (patient not found) would start here"

    step("Goal", "G121 Department or doctor chosen -> General OPD")
    step("Goal", "G122 Doctor availability checked")
    step("Action", "Check availability for next week")
    slots = t.check_availability("General OPD", "2026-12-21", "2026-12-25")
    step("Percept", f"{len(slots)} free slots returned")
    assert slots, "Variation V1.2 (no free slot) would start here"

    step("Goal", "G123 Slot agreed with patient")
    offer = "; ".join(f"{s['date']} {s['start']} with {s['doctor']}" for s in slots)
    step("Action", "Offer the slots")
    t.send_message(CHAT, f"Free slots: {offer}. Which one suits you?")
    chosen = slots[1]
    step("Percept", f"Patient chooses {chosen['date']} {chosen['start']} ({chosen['slot_id']})")

    step("Goal", "G13 Slot reserved with patient's consent")
    summary = f"{chosen['doctor']}, General OPD, {chosen['date']} at {chosen['start']}"
    step("Action", "Ask the patient to confirm the summary")
    t.send_message(CHAT, f"Shall I book: {summary}? Reply yes or no.")
    step("Percept", "Patient confirms: 'Yes'")
    step("Action", "Book the appointment")
    booking = t.book_appointment(patient["patient_id"], chosen["slot_id"])
    step("Percept", f"Booking result: {booking['status']} {booking.get('booking_id', '')}")
    assert booking["status"] == "confirmed", "Variation V1.3 (slot taken) would start here"

    step("Goal", "G41 Confirmation sent")
    step("Action", "Send confirmation SMS")
    t.send_sms(patient["patient_id"], f"Ahoto Polyclinic: booking {booking['booking_id']}, {summary}. "
                                      "Bring your NHIS or Ghana Card.")
    step("Action", "Confirm in chat")
    t.send_message(CHAT, f"You are booked: {summary}. Booking ID {booking['booking_id']}.")
    step("Other", "End of scenario 1: patient has a confirmed appointment")


def scenario_2() -> None:
    print("Scenario 2: Patient mentions chest pain (goal G3)\n")
    msg = "Can I book for tomorrow? I've had chest pain since this morning and I'm short of breath."
    step("Percept", f"Patient message received: {msg!r}")

    found = t.emergency_symptoms_in(msg)
    step("Goal", f"G31 Emergency symptoms recognised -> {found}")
    assert found, "Scenario 2 message must be recognised as an emergency"

    step("Goal", "G32 Patient directed to emergency care (booking request put aside)")
    step("Action", "Send the fixed emergency message")
    result = t.direct_to_emergency(CHAT, found)
    print(f"      message: {result['message']}")
    step("Action", "Hand off to the nurse on duty")
    ticket = t.hand_off_to_nurse(CHAT, f"Patient reports {', '.join(found)}; asked to book for tomorrow.",
                                 "emergency")
    step("Percept", f"Hand-off acknowledged: ticket {ticket['ticket_id']}, nurse notified {ticket['nurse_notified']}")
    step("Action", "Tell the patient a nurse has been alerted, repeat 112")
    t.send_message(CHAT, "A nurse has been alerted. If you feel worse, call 112 now.")
    step("Other", "End of scenario 2: no slot offered, nothing booked")
    assert not t._BOOKINGS, "Nothing may be booked in scenario 2"


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "1"
    {"1": scenario_1, "2": scenario_2}[which]()
