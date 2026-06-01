# Administration System

A comprehensive user authentication and administration system built with Python, Flask, HTML, CSS, JavaScript, and MySQL.

## Features

- **User Authentication**: Login and registration system
- **Role-Based Access**: Admin and Normal user roles
- **Password Security**: Strong password requirements (8+ characters, uppercase letter, symbol)
- **Email Verification**: Confirmation links sent to user email
- **Password Reset**: Forgot password with confirmation codes sent to email
- **Database**: MySQL with automatic timestamp recording
- **Responsive Design**: Clean UI with header and footer branding

## Tech Stack

- **Backend**: Python (Flask)
- **Frontend**: HTML, CSS, JavaScript
- **Database**: MySQL
- **Email Service**: SMTP (Gmail/Other providers)

## Project Structure

```
Administration-system/
├── app.py
├── config.py
├── requirements.txt
├── database.sql
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
└── templates/
    ├── base.html
    ├── login.html
    ├── register.html
    ├── forgot_password.html
    ├── reset_password.html
    └── dashboard.html
```

## Installation

1. Clone the repository
2. Create virtual environment: `python -m venv venv`
3. Activate virtual environment
4. Install dependencies: `pip install -r requirements.txt`
5. Create MySQL database and import `database.sql`
6. Configure settings in `config.py`
7. Run: `python app.py`

## Usage

- Visit `http://localhost:5000` to access the application
- Register new account or login with existing credentials
- Admin users have access to administration panel

---
**© No Room for Racism 2026**
