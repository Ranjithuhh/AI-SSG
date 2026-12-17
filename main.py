# Event Registration System
# Python 3 | Core Python only

EVENT_FILE = "events.txt"
REG_FILE = "registrations.txt"


def load_events():
    events = []
    try:
        with open(EVENT_FILE, "r") as file:
            next(file, None)
            for line in file:
                parts = line.strip().split("|")
                if len(parts) == 7:
                    events.append({
                        "id": parts[0], "name": parts[1], "date": parts[2],
                        "slot": parts[3], "venue": parts[4],
                        "seats": int(parts[5]), "fee": int(parts[6])
                    })
    except FileNotFoundError:
        save_events(events)
    except ValueError:
        print("Warning: Invalid number found in events.txt.")
    return events


def save_events(events):
    with open(EVENT_FILE, "w") as file:
        file.write("EventID|Name|Date|Slot|Venue|Seats|Fee\n")
        for e in events:
            file.write(f'{e["id"]}|{e["name"]}|{e["date"]}|{e["slot"]}|'
                       f'{e["venue"]}|{e["seats"]}|{e["fee"]}\n')


def load_registrations():
    registrations = []
    try:
        with open(REG_FILE, "r") as file:
            next(file, None)
            for line in file:
                parts = line.strip().split("|")
                if len(parts) == 6:
                    registrations.append({
                        "regno": parts[0], "eventid": parts[1],
                        "name": parts[2], "dept": parts[3],
                        "phone": parts[4], "status": parts[5]
                    })
    except FileNotFoundError:
        save_registrations(registrations)
    return registrations


def save_registrations(registrations):
    with open(REG_FILE, "w") as file:
        file.write("RegisterNo|EventID|Name|Dept|Phone|Status\n")
        for r in registrations:
            file.write(f'{r["regno"]}|{r["eventid"]}|{r["name"]}|'
                       f'{r["dept"]}|{r["phone"]}|{r["status"]}\n')


def valid_date(date):
    parts = date.split("-")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return False
    day, month, year = map(int, parts)
    if year < 1 or month < 1 or month > 12:
        return False
    days = [31, 29 if (year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)) else 28,
            31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return 1 <= day <= days[month - 1]


def registered_count(eventid, registrations):
    return sum(1 for r in registrations
               if r["eventid"] == eventid and r["status"] == "REGISTERED")


def find_event(eventid, events):
    for event in events:
        if event["id"].lower() == eventid.lower():
            return event
    return None


def display_events(events, registrations):
    if not events:
        print("\nNo events available.")
        return
    print("\nEVENT LIST")
    print("-" * 92)
    print(f'{"ID":<7}{"Name":<25}{"Date":<13}{"Slot":<7}{"Venue":<20}{"Seats":<10}Fee')
    print("-" * 92)
    for e in events:
        count = registered_count(e["id"], registrations)
        print(f'{e["id"]:<7}{e["name"][:24]:<25}{e["date"]:<13}{e["slot"]:<7}'
              f'{e["venue"][:19]:<20}{count}/{e["seats"]:<8}{e["fee"]}')
    print("-" * 92)


def add_event(events):
    print("\nADD EVENT")
    eventid = input("Event ID: ").strip().upper()
    if not eventid or "|" in eventid or find_event(eventid, events):
        print("Invalid or duplicate Event ID.")
        return
    name = input("Event name: ").strip()
    date = input("Date (DD-MM-YYYY): ").strip()
    slot = input("Slot (FN/AN): ").strip().upper()
    venue = input("Venue: ").strip()
    try:
        seats = int(input("Seat limit: "))
        fee = int(input("Registration fee: "))
    except ValueError:
        print("Seats and fee must be numbers.")
        return
    if (not name or not venue or "|" in name or "|" in venue or
            not valid_date(date) or slot not in ("FN", "AN") or seats <= 0 or fee < 0):
        print("Invalid event details. Check date, slot, seats and fee.")
        return
    events.append({"id": eventid, "name": name, "date": date, "slot": slot,
                   "venue": venue, "seats": seats, "fee": fee})
    save_events(events)
    print("Event added successfully.")


def register_participant(events, registrations):
    print("\nPARTICIPANT REGISTRATION")
    eventid = input("Event ID: ").strip().upper()
    event = find_event(eventid, events)
    if not event:
        print("Event ID not found.")
        return

    regno = input("Register number: ").strip().upper()
    name = input("Participant name: ").strip()
    dept = input("Department: ").strip()
    phone = input("Phone: ").strip()

    if not all((regno, name, dept, phone)) or any(
            "|" in value for value in (regno, name, dept, phone)):
        print("All fields are required. The '|' character is not allowed.")
        return
    if any(r["regno"].lower() == regno.lower() and r["eventid"] == eventid
           for r in registrations):
        print("This participant has already registered for this event.")
        return

    for r in registrations:
        if r["regno"].lower() == regno.lower() and r["status"] in ("REGISTERED", "WAITLIST"):
            other = find_event(r["eventid"], events)
            if other and other["date"] == event["date"] and other["slot"] == event["slot"]:
                print("This participant already has an entry for an event in the same date and slot.")
                return

    status = ("REGISTERED" if registered_count(eventid, registrations) < event["seats"]
              else "WAITLIST")
    registrations.append({"regno": regno, "eventid": eventid, "name": name,
                          "dept": dept, "phone": phone, "status": status})
    save_registrations(registrations)

    if status == "REGISTERED":
        print(f"Registration successful! Fee: Rs.{event['fee']}")
    else:
        position = sum(1 for r in registrations
                       if r["eventid"] == eventid and r["status"] == "WAITLIST")
        print(f"{event['name']} is full ({registered_count(eventid, registrations)}/{event['seats']}).")
        print(f"{name} added to the waitlist at position {position}.")


def cancel_registration(events, registrations):
    print("\nCANCEL REGISTRATION")
    eventid = input("Event ID: ").strip().upper()
    regno = input("Register number: ").strip().upper()
    target = None
    for r in registrations:
        if r["eventid"] == eventid and r["regno"].lower() == regno.lower():
            target = r
            break
    if not target:
        print("Registration not found.")
        return

    old_status = target["status"]
    registrations.remove(target)
    print("Registration cancelled.")

    if old_status == "REGISTERED":
        for r in registrations:
            if r["eventid"] == eventid and r["status"] == "WAITLIST":
                r["status"] = "REGISTERED"
                event = find_event(eventid, events)
                print(f'{r["name"]} moved from the waitlist to REGISTERED for {event["name"]}.')
                break
    save_registrations(registrations)


def event_report(events, registrations):
    print("\nEVENT REPORT")
    if not events:
        print("No events available.")
        return
    total_fees = 0
    for e in events:
        registered = [r for r in registrations
                      if r["eventid"] == e["id"] and r["status"] == "REGISTERED"]
        waiting = [r for r in registrations
                   if r["eventid"] == e["id"] and r["status"] == "WAITLIST"]
        fees = len(registered) * e["fee"]
        total_fees += fees
        print(f'\n{e["id"]} - {e["name"]} ({e["date"]}, {e["slot"]})')
        print(f'Registered: {len(registered)} | Waitlist: {len(waiting)} | Fees collected: Rs.{fees}')
        if registered:
            print("Registered participants:")
            for r in registered:
                print(f'  {r["regno"]} | {r["name"]} | {r["dept"]} | {r["phone"]}')
        else:
            print("Registered participants: None")
    print(f"\nTotal fees collected: Rs.{total_fees}")


def participant_events(registrations):
    regno = input("\nEnter register number: ").strip().upper()
    found = [r for r in registrations if r["regno"].lower() == regno.lower()]
    if not found:
        print("No registrations found for this participant.")
        return
    print(f"\nEvents for {regno}:")
    for r in found:
        print(f'{r["eventid"]} | {r["name"]} | {r["status"]}')


def main():
    events = load_events()
    registrations = load_registrations()

    while True:
        print("\n===== EVENT REGISTRATION SYSTEM =====")
        print("1. Display all events")
        print("2. Add event")
        print("3. Register participant")
        print("4. Cancel registration")
        print("5. Event report")
        print("6. View events for a participant")
        print("7. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            display_events(events, registrations)
        elif choice == "2":
            add_event(events)
        elif choice == "3":
            register_participant(events, registrations)
        elif choice == "4":
            cancel_registration(events, registrations)
        elif choice == "5":
            event_report(events, registrations)
        elif choice == "6":
            participant_events(registrations)
        elif choice == "7":
            print("Thank you for using Event Registration System.")
            break
        else:
            print("Invalid choice. Enter a number from 1 to 7.")


if __name__ == "__main__":
    main()
