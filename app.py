
import streamlit as st
from db import get_connection

st.set_page_config(
    page_title="Event Registration System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🎓 Event Registration System")
st.caption("College Event Management & Registration Portal")

st.divider()

# Sidebar navigation
st.sidebar.title("🎓 ERS Portal")
st.sidebar.caption("Event Management System")
st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "View Events",
        "Add Event",
        "Register Participant",
        "Cancel Registration",
        "Event Reports",
        "Participant Report",
        "Particular Event Report"
    ],
    index=0
)

st.sidebar.divider()
st.sidebar.caption("Python + MySQL + Streamlit")

try:
    con = get_connection()
    cur = con.cursor(dictionary=True)

    if page == "Dashboard":

        st.subheader("Event Dashboard")

        cur.execute("SELECT COUNT(*) AS total FROM events")
        total_events = cur.fetchone()["total"]

        cur.execute("SELECT COUNT(*) AS total FROM registrations")
        total_registrations = cur.fetchone()["total"]

        cur.execute("""
            SELECT COUNT(*) AS total FROM registrations
            WHERE status = 'REGISTERED'
        """)
        registered = cur.fetchone()["total"]

        cur.execute("""
            SELECT COUNT(*) AS total FROM registrations
            WHERE status = 'WAITLIST'
        """)
        waitlisted = cur.fetchone()["total"]

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                label="Total Events",
                value=total_events,
                help="Total events available in the database"
            )

        with col2:
            st.metric(
                label="Total Registrations",
                value=total_registrations
            )

        with col3:
            st.metric(
                label="Registered",
                value=registered
            )

        with col4:
            st.metric(
                label="Waitlisted",
                value=waitlisted
            )

    elif page == "View Events":

        st.subheader("Available Events")

        cur.execute("""
            SELECT event_id, name,
                   DATE_FORMAT(date, '%d-%m-%Y') AS date,
                   slot, venue, seats, fee
            FROM events
        """)

        events = cur.fetchall()

        st.dataframe(
         events,
        use_container_width=True,
        hide_index=True
        )

    elif page == "Add Event":

        st.subheader("Add New Event")

        with st.form("event_form"):

            eventid = st.text_input("Event ID").strip().upper()
            name = st.text_input("Event Name")
            date = st.date_input("Event Date")
            slot = st.selectbox("Slot", ["FN", "AN"])
            venue = st.text_input("Venue")
            seats = st.number_input(
                "Seat Limit", min_value=1, step=1
            )
            fee = st.number_input(
                "Registration Fee", min_value=0, step=1
            )

            submit = st.form_submit_button("Add Event")

            if submit:

                if not eventid or not name.strip() or not venue.strip():
                    st.error("Please fill all required fields.")

                else:
                    try:
                        cur.execute("""
                            INSERT INTO events
                            (event_id, name, date, slot, venue, seats, fee)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """, (
                            eventid, name.strip(), date,
                            slot, venue.strip(), seats, fee
                        ))

                        con.commit()
                        st.success("Event added successfully!")

                    except Exception as e:
                        con.rollback()
                        st.error(f"Unable to add event: {e}")



    elif page == "Register Participant":

        st.subheader("Participant Registration")

        # Get available events
        cur.execute("""
            SELECT event_id, name
            FROM events
            ORDER BY date
        """)
        event_options = cur.fetchall()

        con.commit()  # Close the read transaction

        if not event_options:
            st.warning("No events available.")

        else:
            event_names = {
                e["event_id"]: e["name"]
                for e in event_options
            }

            with st.form("registration_form"):

                eventid = st.selectbox(
                    "Select Event",
                    list(event_names.keys()),
                    format_func=lambda x: f"{x} - {event_names[x]}"
                )

                regno = st.text_input("Register Number").strip().upper()
                name = st.text_input("Participant Name").strip()
                dept = st.text_input("Department").strip()
                phone = st.text_input("Phone Number").strip()

                submit = st.form_submit_button("Register Participant")

                if submit:

                    if not all([regno, name, dept, phone]):
                        st.error("Please fill all fields.")

                    elif any("|" in x for x in [regno, name, dept, phone]):
                        st.error("'|' character is not allowed.")

                    else:
                        try:
                            con.start_transaction()

                            # Lock the selected event row
                            cur.execute("""
                                SELECT date, slot, seats, fee, name
                                FROM events
                                WHERE event_id = %s
                                FOR UPDATE
                            """, (eventid,))

                            event = cur.fetchone()

                            # Check duplicate registration
                            cur.execute("""
                                SELECT registration_id
                                FROM registrations
                                WHERE LOWER(regno) = LOWER(%s)
                                AND event_id = %s
                            """, (regno, eventid))

                            duplicate = cur.fetchone()

                            if duplicate:
                                con.rollback()
                                st.error(
                                    "Participant already registered for this event."
                                )

                            else:
                                # Check same date and slot conflict
                                cur.execute("""
                                    SELECT r.registration_id
                                    FROM registrations r
                                    JOIN events e
                                    ON r.event_id = e.event_id
                                    WHERE LOWER(r.regno) = LOWER(%s)
                                    AND r.status IN ('REGISTERED', 'WAITLIST')
                                    AND e.date = %s
                                    AND e.slot = %s
                                    LIMIT 1
                                """, (regno, event["date"], event["slot"]))

                                conflict = cur.fetchone()

                                if conflict:
                                    con.rollback()
                                    st.error(
                                        "Participant already has an entry "
                                        "for another event on the same date and slot."
                                    )

                                else:
                                    # Count registered participants
                                    cur.execute("""
                                        SELECT COUNT(*) AS total
                                        FROM registrations
                                        WHERE event_id = %s
                                        AND status = 'REGISTERED'
                                    """, (eventid,))

                                    registered_count = cur.fetchone()["total"]

                                    # Decide registration status
                                    if registered_count < event["seats"]:
                                        status = "REGISTERED"
                                    else:
                                        status = "WAITLIST"

                                    # Insert registration
                                    cur.execute("""
                                        INSERT INTO registrations
                                        (regno, event_id, name, dept, phone, status)
                                        VALUES (%s, %s, %s, %s, %s, %s)
                                    """, (
                                        regno, eventid, name,
                                        dept, phone, status
                                    ))

                                    # Calculate waitlist position
                                    if status == "WAITLIST":
                                        cur.execute("""
                                            SELECT COUNT(*) AS total
                                            FROM registrations
                                            WHERE event_id = %s
                                            AND status = 'WAITLIST'
                                        """, (eventid,))

                                        position = cur.fetchone()["total"]

                                    con.commit()

                                    if status == "REGISTERED":
                                        st.success(
                                            "Registration successful!"
                                        )
                                        st.info(
                                            f"Registration Fee: Rs. {event['fee']}"
                                        )
                                    else:
                                        st.warning(
                                            "Event is full! Participant added to waitlist."
                                        )
                                        st.info(
                                            f"Waitlist Position: {position}"
                                        )

                        except Exception as e:
                            con.rollback()
                            st.error(f"Registration failed: {e}")



    elif page == "Cancel Registration":

        st.subheader("Cancel Participant Registration")

        cur.execute("""
            SELECT registration_id, regno, name, event_id, status
            FROM registrations
            ORDER BY registration_id
        """)

        registration_options = cur.fetchall()
        con.commit()

        if not registration_options:
            st.info("No registrations available to cancel.")

        else:
            registration_labels = {
                r["registration_id"]:
                f'{r["regno"]} - {r["name"]} ({r["event_id"]}) - {r["status"]}'
                for r in registration_options
            }

            with st.form("cancel_form"):

                selected_id = st.selectbox(
                    "Select Registration",
                    list(registration_labels.keys()),
                    format_func=lambda x: registration_labels[x]
                )

                submit = st.form_submit_button("Cancel Registration")

                if submit:

                    try:
                        con.start_transaction()

                        # Lock the event row
                        cur.execute("""
                            SELECT event_id
                            FROM events
                            WHERE event_id = (
                                SELECT event_id
                                FROM registrations
                                WHERE registration_id = %s
                            )
                            FOR UPDATE
                        """, (selected_id,))

                        event = cur.fetchone()

                        if event is None:
                            con.rollback()
                            st.error("Registration or event not found.")

                        else:
                            # Get registration details
                            cur.execute("""
                                SELECT regno, status, event_id
                                FROM registrations
                                WHERE registration_id = %s
                            """, (selected_id,))

                            registration = cur.fetchone()

                            if registration is None:
                                con.rollback()
                                st.error("Registration not found.")

                            else:
                                # Delete registration
                                cur.execute("""
                                    DELETE FROM registrations
                                    WHERE registration_id = %s
                                """, (selected_id,))

                                promoted = None

                                # Promote first waitlisted participant
                                if registration["status"] == "REGISTERED":

                                    cur.execute("""
                                        SELECT registration_id, regno, name
                                        FROM registrations
                                        WHERE event_id = %s
                                        AND status = 'WAITLIST'
                                        ORDER BY registration_id
                                        LIMIT 1
                                        FOR UPDATE
                                    """, (registration["event_id"],))

                                    promoted = cur.fetchone()

                                    if promoted:
                                        cur.execute("""
                                            UPDATE registrations
                                            SET status = 'REGISTERED'
                                            WHERE registration_id = %s
                                        """, (promoted["registration_id"],))

                                con.commit()

                                st.success("Registration cancelled successfully!")

                                if promoted:
                                    st.info(
                                        f'Waitlisted participant {promoted["name"]} '
                                        f'({promoted["regno"]}) has been promoted!'
                                    )

                    except Exception as e:
                        con.rollback()
                        st.error(f"Cancellation failed: {e}")



    elif page == "Event Reports":

        st.subheader("Event Reports")

        cur.execute("""
            SELECT
                e.event_id,
                e.name,
                DATE_FORMAT(e.date, '%d-%m-%Y') AS date,
                e.seats,
                COALESCE(r.registered, 0) AS registered,
                COALESCE(r.waitlisted, 0) AS waitlisted,
                GREATEST(e.seats - COALESCE(r.registered, 0), 0)
                    AS available_seats,
                ROUND(COALESCE(r.registered, 0) * e.fee, 2)
                    AS revenue
            FROM events e
            LEFT JOIN (
                SELECT
                    event_id,
                    SUM(status = 'REGISTERED') AS registered,
                    SUM(status = 'WAITLIST') AS waitlisted
                FROM registrations
                GROUP BY event_id
            ) r ON e.event_id = r.event_id
            ORDER BY e.date
        """)

        reports = cur.fetchall()

        st.dataframe(reports, use_container_width=True)

        total_revenue = sum(float(r["revenue"]) for r in reports)

        st.metric("Total Revenue", f"Rs. {total_revenue:.2f}")



    elif page == "Participant Report":

        st.subheader("Participant Report")

        cur.execute("""
            SELECT DISTINCT regno, name
            FROM registrations
            ORDER BY regno
        """)

        participants = cur.fetchall()

        if not participants:
            st.info("No participant registrations found.")

        else:
            participant_options = {
                p["regno"]: p["name"]
                for p in participants
            }

            selected_regno = st.selectbox(
                "Select Participant",
                list(participant_options.keys()),
                format_func=lambda x:
                    f"{x} - {participant_options[x]}"
            )

            cur.execute("""
                SELECT
                    r.event_id,
                    e.name AS event_name,
                    DATE_FORMAT(e.date, '%d-%m-%Y') AS date,
                    e.slot,
                    e.venue,
                    r.status
                FROM registrations r
                JOIN events e ON r.event_id = e.event_id
                WHERE r.regno = %s
                ORDER BY e.date
            """, (selected_regno,))

            participant_events = cur.fetchall()

            st.write(f"Participant: {participant_options[selected_regno]}")
            st.dataframe(
                participant_events,
                use_container_width=True
            )



    elif page == "Particular Event Report":

        st.subheader("Particular Event Report")

        cur.execute("""
            SELECT event_id, name
            FROM events
            ORDER BY date
        """)

        event_options = cur.fetchall()

        if not event_options:
            st.info("No events available.")

        else:
            event_names = {
                e["event_id"]: e["name"]
                for e in event_options
            }

            selected_event = st.selectbox(
                "Select Event",
                list(event_names.keys()),
                format_func=lambda x:
                    f"{x} - {event_names[x]}"
            )

            cur.execute("""
                SELECT
                    COUNT(CASE WHEN status = 'REGISTERED'
                               THEN 1 END) AS registered,
                    COUNT(CASE WHEN status = 'WAITLIST'
                               THEN 1 END) AS waitlisted
                FROM registrations
                WHERE event_id = %s
            """, (selected_event,))

            counts = cur.fetchone()

            col1, col2 = st.columns(2)
            col1.metric("Registered", counts["registered"])
            col2.metric("Waitlisted", counts["waitlisted"])

            cur.execute("""
                SELECT regno, name, dept, phone, status
                FROM registrations
                WHERE event_id = %s
                ORDER BY registration_id
            """, (selected_event,))

            participants = cur.fetchall()

            st.write("### Participant Details")

            if participants:
                st.dataframe(
                    participants,
                    use_container_width=True
                )
            else:
                st.info("No participants registered for this event.")


    cur.close()
    con.close()

except Exception as e:
    st.error(f"Database error: {e}")
