# Smart Campus Event Management System

A student-facing campus event registration portal developed
using Python, Streamlit and SQLite.

## Overview

Smart Campus provides a centralized platform for students
to discover campus events, register using their student
profiles and manage their event registrations.

The application uses predefined demonstration events and
includes a restricted, read-only organizer reporting portal, but does not include administrator access or event management functionality.

## Features

- Student account creation and authentication
- Secure password hashing using PBKDF2-SHA256
- Personalized student dashboard
- Live event and registration statistics
- Event search and category filtering
- Detailed event information
- Automatic student profile retrieval
- Event registration
- Duplicate registration prevention
- Registration deadline validation
- Event capacity enforcement
- Registration history
- Downloadable PDF event brochures
- Personalized PDF registration confirmations
- Persistent SQLite database
- Automated backend testing

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Application programming |
| Streamlit | User interface |
| SQLite | Database management |
| ReportLab | PDF document generation |
| hashlib | Password hashing |
| unittest | Automated testing |
| Git and GitHub | Version control |

## Installation

Clone the repository:

```bash
git clone https://github.com/vihaanshettyvs/smart-campus-management-system.git
cd smart-campus-management-system
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch the application:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

The database and predefined events are initialized
automatically when the application starts.

## Project Structure

| File | Responsibility |
|------|----------------|
| app.py | Main application and navigation |
| auth.py | Student authentication |
| database.py | SQLite database infrastructure |
| student.py | Event browsing and registration |
| events.py | Predefined event initialization |
| documents.py | PDF generation |
| styles.py | Custom interface styling |
| test_system.py | Automated backend tests |
| requirements.txt | Python dependencies |
| .streamlit/config.toml | Application theme |

## Database Design

The database consists of three relational tables:

- users: Student account information and an internal
  event committee record.
- events: Event details, deadlines and capacities.
- registrations: Relationships between students and events.

Primary keys, foreign keys and unique constraints maintain
data integrity.

The internal event committee record cannot log in.

## Security and Validation

- Passwords are stored as salted PBKDF2-SHA256 hashes.
- Parameterized SQL queries prevent SQL injection through
  application inputs.
- Duplicate email addresses and USNs are rejected.
- Duplicate event registrations are prevented.
- Registration transactions enforce capacity restrictions.
- Students can access only their own registration history.

## Automated Testing

Run the test suite:

```bash
python -m unittest test_system -v
```

The project includes 15 automated tests covering password
security, account validation, event initialization,
registration restrictions and registration history.

The tests use temporary databases and do not modify
existing student records.

## Limitations

- Events are fictional demonstration events.
- Event dates are generated during initial database setup.
- The application is designed for local academic demonstration.
- College email ownership and student identity are not
  independently verified.
- Generated PDFs are demonstration documents, not official
  college-issued documents.
- No administrator interface, payment processing or
  notification services are included.

## Future Scope

- Verified institutional authentication
- Integration with official college event systems
- Email notifications and event reminders
- Personalized event recommendations
- Production deployment

## Academic Project

Developed as a Python programming project by students
of RV College of Engineering.


## Organizer Reporting Portal

The application includes a restricted, read-only organizer portal.

### Features

- Event-wise registration statistics
- Student names, USNs, emails and academic details
- Event capacity and remaining seat information
- Individual event registration CSV downloads
- Consolidated CSV reports across all events
- Role-based access control
- CSV formula injection protection

### Organizer Account Setup

After installing the dependencies, run:

    python setup_organizer.py

Enter and confirm a secure password when prompted.

Launch the application:

    python -m streamlit run app.py

Organizer login email:

    committee@example.invalid

Use the password configured during setup.

Organizer credentials are stored as salted password hashes
in the local SQLite database. No password is included in
the repository.

Student signup remains restricted to student accounts.
Organizers cannot create, edit or delete events through
the reporting portal.

### Updated Automated Testing

Run both test suites:

    python -m unittest test_system test_organizer -v

The project contains 24 automated tests covering authentication,
registration, database integrity, organizer access restrictions,
report generation and CSV export.

