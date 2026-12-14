# Lab 5, Part C: Long-term memory notes

## What the memory stores

`memory.json` holds **one preference per user**: `preferred_language`. It is loaded at the start of
each session and put into the prompt as `USER PREFERENCE`. `rag_agent.py` refuses to save any other
key (`ALLOWED_PREFERENCES`), and a preference is only saved when the patient asks for it
(`/language Twi`), which is their consent. The users (`ama`, `kwame`) are fictional.

## What this assistant must never store, and why (Data Protection Act, 2012 (Act 843))

1. **Diagnoses, symptoms, test results or medicines** a patient mentions. Under Act 843 health information is *special personal data*, which may be processed only with explicit consent or for a stated medical purpose. A help desk that answers opening hours has no such purpose, so it must not keep it.
2. **NHIS numbers, Ghana Card numbers, phone numbers or dates of birth.** They identify the patient and are not needed to answer questions about hours or services. Act 843 requires that we collect only data that is adequate, relevant and *not excessive* for the purpose (minimality), and storing them would only create a leak risk.
3. **Full conversation transcripts kept indefinitely.** Act 843 says personal data must not be kept longer than the purpose needs (retention limits) and the patient has the right to see and correct or delete what is held. Short-term history lives only in the running session and is discarded when it ends; only the one preference survives.

## Check (`evidence/memory_check.txt`)

- Saving `nhis_number` for a user is refused: `Not allowed to store 'nhis_number' (see notes.md)`.
- User `kwame` (preference Twi) asked "Is the pharmacy open on Sunday?" and got a reply in Twi with the
  citation `[opening_hours.md]`, so the stored preference reaches the prompt. _To do: check the Twi
  wording myself; a small model's Twi may be clumsy, and a patient-facing reply would need a fluent reviewer._
