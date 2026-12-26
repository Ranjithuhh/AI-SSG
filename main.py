# Event Registration System
# Python 3 | Core Python only
from db import get_connection

EVENT_FILE = "events.txt"
REG_FILE = "registrations.txt"



def load_events():
    con = get_connection()
    cur = con.cursor(dictionary=True)

    cur.execute("""
        SELECT event_id AS id, name,
               DATE_FORMAT(date, '%d-%m-%Y') AS date,
               slot, venue, seats, fee
        FROM events
    """)

    events = cur.fetchall()

    cur.close()
    con.close()

    return events



def load_registrations():
    con = get_connection()
    cur = con.cursor(dictionary=True)

    cur.execute("""
        SELECT regno, event_id AS eventid,
               name, dept, phone, status
        FROM registrations
        ORDER BY registration_id
    """)

    registrations = cur.fetchall()

    cur.close()
    con.close()

    return registrations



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
            not valid_date(date) or slot not in ("FN", "AN")
            or seats <= 0 or fee < 0):
        print("Invalid event details.")
        return

    try:
        con = get_connection()
        cur = con.cursor()

        query = """
            INSERT INTO events
            (event_id, name, date, slot, venue, seats, fee)
            VALUES (%s, %s, STR_TO_DATE(%s, '%d-%m-%Y'), %s, %s, %s, %s)
        """

        values = (eventid, name, date, slot, venue, seats, fee)

        cur.execute(query, values)
        con.commit()

        events.append({
            "id": eventid,
            "name": name,
            "date": date,
            "slot": slot,
            "venue": venue,
            "seats": seats,
            "fee": fee
        })

        print("Event added successfully.")

    except Exception as e:
        if 'con' in locals() and con.is_connected():
            con.rollback()
        print("Database error:", e)

    finally:
        if 'cur' in locals():
            cur.close()
        if 'con' in locals() and con.is_connected():
            con.close()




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
        print("All fields are required.")
        return

    con = None
    cur = None

    try:
        con = get_connection()
        con.start_transaction()
        cur = con.cursor(dictionary=True)

        # Lock the event row during registration
        cur.execute(
            "SELECT seats FROM events WHERE event_id = %s FOR UPDATE",
            (eventid,)
        )
        event_data = cur.fetchone()

        if not event_data:
            print("Event not found in database.")
            con.rollback()
            return

        # Check duplicate registration
        cur.execute("""
            SELECT COUNT(*) AS total
            FROM registrations
            WHERE LOWER(regno) = LOWER(%s) AND event_id = %s
        """, (regno, eventid))

        if cur.fetchone()["total"] > 0:
            print("Already registered for this event.")
            con.rollback()
            return

        # Check same date and slot
        cur.execute("""
            SELECT COUNT(*) AS total
            FROM registrations r
            JOIN events e ON r.event_id = e.event_id
            JOIN events target ON target.event_id = %s
            WHERE LOWER(r.regno) = LOWER(%s)
            AND r.status IN ('REGISTERED', 'WAITLIST')
            AND e.date = target.date
            AND e.slot = target.slot
        """, (eventid, regno))

        if cur.fetchone()["total"] > 0:
            print("Already has an entry for an event in the same date and slot.")
            con.rollback()
            return

        # Count registered participants
        cur.execute("""
            SELECT COUNT(*) AS total
            FROM registrations
            WHERE event_id = %s AND status = 'REGISTERED'
        """, (eventid,))

        count = cur.fetchone()["total"]

        status = ("REGISTERED" if count < event_data["seats"]
                  else "WAITLIST")

        # Insert participant into database
        cur.execute("""
            INSERT INTO registrations
            (regno, event_id, name, dept, phone, status)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (regno, eventid, name, dept, phone, status))

        # Find waitlist position
        position = 0

        if status == "WAITLIST":
            cur.execute("""
                SELECT COUNT(*) AS total
                FROM registrations
                WHERE event_id = %s AND status = 'WAITLIST'
            """, (eventid,))
            position = cur.fetchone()["total"]

        con.commit()

        # Update local list
        registrations.append({
            "regno": regno,
            "eventid": eventid,
            "name": name,
            "dept": dept,
            "phone": phone,
            "status": status
        })

        if status == "REGISTERED":
            print(f"Registration successful! Fee: Rs.{event['fee']}")
        else:
            print(f"{event['name']} is full.")
            print(f"{name} added to waitlist at position {position}.")

    except Exception as e:
        if con and con.is_connected():
            con.rollback()
        print("Database error:", e)

    finally:
        if cur:
            cur.close()
        if con and con.is_connected():
            con.close()




def cancel_registration(events, registrations):
    print("\nCANCEL REGISTRATION")

    eventid = input("Event ID: ").strip().upper()
    regno = input("Register number: ").strip().upper()

    con = None
    cur = None

    try:
        con = get_connection()
        con.start_transaction()
        cur = con.cursor(dictionary=True)

        # Lock the event row
        cur.execute("""
            SELECT event_id FROM events
            WHERE event_id = %s FOR UPDATE
        """, (eventid,))

        if not cur.fetchone():
            print("Event ID not found.")
            con.rollback()
            return

        # Find registration
        cur.execute("""
            SELECT registration_id, status
            FROM registrations
            WHERE event_id = %s AND LOWER(regno) = LOWER(%s)
        """, (eventid, regno))

        target = cur.fetchone()

        if not target:
            print("Registration not found.")
            con.rollback()
            return

        # Delete registration
        cur.execute("""
            DELETE FROM registrations
            WHERE registration_id = %s
        """, (target["registration_id"],))

        print("Registration cancelled.")

        # Promote first waitlisted participant
        promoted = None

        if target["status"] == "REGISTERED":

            cur.execute("""
                SELECT registration_id, regno, name
                FROM registrations
                WHERE event_id = %s AND status = 'WAITLIST'
                ORDER BY registration_id
                LIMIT 1 FOR UPDATE
            """, (eventid,))

            promoted = cur.fetchone()

            if promoted:
                cur.execute("""
                    UPDATE registrations
                    SET status = 'REGISTERED'
                    WHERE registration_id = %s
                """, (promoted["registration_id"],))

        con.commit()

        # Update local registration list
        registrations[:] = [
            r for r in registrations
            if not (r["eventid"] == eventid
                    and r["regno"].lower() == regno.lower())
        ]

        if promoted:
            for r in registrations:
                if (r["regno"] == promoted["regno"]
                        and r["eventid"] == eventid):
                    r["status"] = "REGISTERED"
                    break

            event = find_event(eventid, events)

            print(
                f"{promoted['name']} moved from the waitlist "
                f"to REGISTERED for {event['name']}."
            )

    except Exception as e:
        if con and con.is_connected():
            con.rollback()
        print("Database error:", e)

    finally:
        if cur:
            cur.close()
        if con and con.is_connected():
            con.close()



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

def view_particular_event(events, registrations):
    eventid = input("Enter Event ID: ").strip().upper()

    event = find_event(eventid, events)

    if not event:
        print("Invalid Event ID.")
        return

    registered = []
    waitlist = []

    for r in registrations:
        if r["eventid"] == eventid:
            if r["status"] == "REGISTERED":
                registered.append(r)
            elif r["status"] == "WAITLIST":
                waitlist.append(r)

    print("\nEvent:", event["name"])
    print("Date:", event["date"])
    print("Venue:", event["venue"])

    print("\nRegistered Participants:")
    for p in registered:
        print(p["regno"], p["name"], p["dept"], p["phone"])

    print("\nWaitlisted Participants:")
    for p in waitlist:
        print(p["regno"], p["name"])

    fees = len(registered) * event["fee"]

    print("\nRegistered Count:", len(registered))
    print("Waitlist Count:", len(waitlist))
    print("Fees Collected: Rs.", fees)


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
        print("7. View particular event report")
        print("8. Exit")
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
            view_particular_event(events,registrations)
        elif choice == "8":
            print("Thank you for using Event Registration System.")
            break
        else:
            print("Invalid choice. Enter a number from 1 to 7.")


if __name__ == "__main__":
    main()
