# 🎓 Event Registration System

A Python-based College Event Registration System with a Streamlit web interface and MySQL database integration.

The application helps manage college events, participant registrations, cancellations, waitlists, and event reports through a simple interactive dashboard.

## 🚀 Features

### Event Management
- View all available events.
- Add new events.
- Store event details in MySQL.

### Participant Management
- Register participants for events.
- Prevent duplicate registrations.
- Prevent same-date and same-slot registration conflicts.
- Automatically assign participants to the registered list or waitlist based on seat availability.
- Cancel participant registrations.
- Automatically promote the first waitlisted participant when a registered participant cancels.

### Reports & Dashboard
- Dashboard with event and registration statistics.
- Event-wise registration reports.
- Participant-wise event reports.
- Particular event participant reports.
- Revenue calculation.

## 🛠️ Technologies Used

- **Programming Language:** Python
- **Database:** MySQL 8.0
- **Web Framework:** Streamlit
- **Database Connector:** mysql-connector-python
- **Environment Variables:** python-dotenv

## 📁 Project Structure

```text
Event_Registration_System/
│
├── app.py
├── main.py
├── db.py
├── db_test.py
├── database.sql
├── requirements.txt
├── README.md
├── .gitignore
├── .env
│
├── events.txt
└── registrations.txt
```

> `.env` contains local database credentials and should not be uploaded to GitHub. The text files are retained as backups from the original CLI version.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Event_Registration_System
```

### 2. Install dependencies

```bash
py -m pip install -r requirements.txt
```

### 3. Create the MySQL database

Open MySQL Workbench or VS Code SQLTools and execute the SQL script in `database.sql`.

This creates the database, tables, and sample event records.

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=event_registration_db
```

Replace the password with your own MySQL password.

### 5. Run the application

```bash
py -m streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## 🗄️ Database Design

The application uses two main tables:

**events**
- event_id (Primary Key)
- name
- date
- slot
- venue
- seats
- fee

**registrations**
- registration_id (Primary Key)
- regno
- event_id (Foreign Key)
- name
- dept
- phone
- status

## 🔐 Important Notes

- MySQL Server must be running before launching the application.
- Configure your own database credentials in `.env`.
- Never commit `.env` or expose database passwords.
- Execute `database.sql` before running the application for the first time.

## 👨‍💻 Author

Developed as a Python and MySQL college project.
