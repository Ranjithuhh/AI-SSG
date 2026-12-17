EVENT REGISTRATION SYSTEM
=========================

Files:
- main.py: Python application
- events.txt: Event details
- registrations.txt: Participant registration and waitlist details
- sample_run.txt: Example terminal output

How to run:
1. Keep all files in the same folder.
2. Open a terminal in that folder.
3. Run: python main.py

Menu features:
1. Display all events.
2. Add a new event.
3. Register a participant.
4. Cancel a registration and promote the first waitlisted participant.
5. View registered count, waitlist count, fees collected and registered participants.
6. View all events for a participant.

Rules:
- Date format: DD-MM-YYYY.
- Slot must be FN or AN.
- A participant cannot register twice for the same event.
- A participant cannot register for two events on the same date and slot.
- When an event is full, new participants are added to its waitlist.
- On cancellation of a registered participant, the first waitlisted participant is promoted.

Storage:
The program reads and writes events.txt and registrations.txt in the same folder.
No external libraries or database are used.
