# Leave Management System

A Django-based Leave Management System designed to simplify employee leave applications and management.

## Features

- Employee registration and login
- Apply for leave
- View leave application status
- Manager approval and rejection
- Leave management dashboard
- User-friendly interface

## Technologies Used

- Python
- Django
- HTML
- CSS
- JavaScript
- Bootstrap
- SQLite

## Project Structure

- `accounts/` – User authentication
- `core/` – Core application pages
- `leaves/` – Leave management functionality
- `leave_management/` – Main Django project configuration
- `templates/` – HTML templates
- `static/` – CSS, JavaScript and images

## Installation and Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/deekshithanaidu31/Leave-Management-System.git
   ```

2. Navigate to the project folder:
   ```bash
   cd Leave-Management-System
   ```

3. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

4. Activate the virtual environment (Windows):
   ```bash
   venv\Scripts\activate
   ```

5. Install dependencies:
   ```bash
   pip install django
   ```

6. Run migrations:
   ```bash
   python manage.py migrate
   ```

7. Start the development server:
   ```bash
   python manage.py runserver
   ```

8. Open `http://127.0.0.1:8000/` in your browser.

## Screenshots

### Home Page
![LeaveEase Home Page](screenshots/home.png)
### Registration Page
![Registration Page](screenshots/register.png)

### Login Page
![Login Page](screenshots/login.png)
## Employee Module

### Employee Dashboard
![Employee Dashboard](screenshots/employee-dashboard.png)

### Monthly Leave Summary
![Monthly Leave Summary](screenshots/monthly-summary.png)

### Leave Applications and Upcoming Approved Leaves
![Leave Applications](screenshots/leave-applications.png)

### Apply for Leave
![Apply for Leave](screenshots/apply-leave.png)

## Manager Module

### Manager Dashboard
![Manager Dashboard](screenshots/manager-dashboard.png)

### Employee Leave Requests
![Manager Leave Requests](screenshots/manager-leave-requests.png)

## Author

Sai Deekshitha Kakitha

[def]: screenshots/home.png