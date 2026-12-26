# Event Registration System

A Python and MySQL-based college event registration system that manages event details, participant registrations, seat availability and waitlists.

## Features

- Add and display events.
- Register participants for events.
- Prevent duplicate registrations.
- Prevent registrations for events with the same date and time slot.
- Automatically maintain waitlists when events are full.
- Promote the first waitlisted participant when a registered participant cancels.
- Generate event reports and calculate fees collected.
- View participant-wise and event-wise registration details.

## Technologies Used

- Python 3
- MySQL
- MySQL Connector/Python
- SQL

## Database Structure

**Database:** `event_registration_db`

**Tables:**
1. `events` – Stores event details, dates, slots, seat limits and registration fees.
2. `registrations` – Stores participant details and registration status.

## Installation

1. Clone this repository.
2. Install the required packages:

   `py -m pip install -r requirements.txt`

3. Create the MySQL database and tables by executing `database.sql`.
4. Create a `.env` file with your MySQL credentials.
5. Run the application:

   `py main.py`

## Project Storage

All event and registration records are maintained in MySQL instead of text files.