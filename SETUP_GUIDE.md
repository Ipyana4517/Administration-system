# Administration System - Setup Guide

## Prerequisites

- Python 3.7+
- MySQL Server
- pip (Python package manager)

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/Ipyana4517/Administration-system.git
cd Administration-system
```

### 2. Create Virtual Environment

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up MySQL Database

```bash
# Connect to MySQL
mysql -u root -p

# Then run the database script
source database.sql;
```

Or import the SQL file directly:

```bash
mysql -u root -p administration_system < database.sql
```

### 5. Configure Environment Variables

Copy `.env.example` to `.env` and update with your settings:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Flask
SECRET_KEY=your-secret-key-here
DEBUG=False

# MySQL
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DB=administration_system

# Email (Gmail SMTP Example)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_FROM=noreply@noroomforracism.com

# Application
APP_URL=http://localhost:5000
```

### 6. Email Configuration (Gmail)

To use Gmail for sending emails:

1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable 2-Step Verification
3. Generate an App Password for "Mail"
4. Use this password in `.env` as `MAIL_PASSWORD`

### 7. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Features

### User Authentication
- ✅ User Registration with email verification
- ✅ User Login
- ✅ Password Reset via email
- ✅ Admin and User roles

### Security Features
- ✅ Password hashing with Werkzeug
- ✅ CSRF protection
- ✅ Email verification tokens
- ✅ Password reset tokens with expiry
- ✅ Session management

### Database
- ✅ User accounts with timestamps
- ✅ Login history tracking
- ✅ Password reset tokens
- ✅ Email verification tokens

### UI/UX
- ✅ Responsive design
- ✅ Real-time password validation
- ✅ Professional styling
- ✅ "No Room For Racism" branding

## Project Structure

```
Administration-system/
├── app.py                           # Main Flask application
├── config.py                        # Configuration settings
├── requirements.txt                 # Python dependencies
├── database.sql                     # Database schema
├── .env.example                     # Environment variables template
├── .gitignore                       # Git ignore rules
├── README.md                        # Project documentation
├── SETUP_GUIDE.md                   # This file
│
├── static/
│   ├── css/
│   │   └── style.css               # Styling
│   └── js/
│       └── script.js               # Frontend functionality
│
└── templates/
    ├── base.html                   # Base template
    ├── login.html                  # Login page
    ├── register.html               # Registration page
    ├── forgot_password.html        # Forgot password page
    ├── reset_password.html         # Password reset page
    ├── dashboard.html              # User dashboard
    ├── 404.html                    # 404 error page
    └── 500.html                    # 500 error page
```

## Using the Application

### Register New Account
1. Click "Register" on the login page
2. Enter username, email, and password
3. Password must have:
   - At least 8 characters
   - At least one uppercase letter
   - At least one special character
4. A verification link will be sent to your email
5. Click the link to verify your account

### Login
1. Enter your email and password
2. Click "Login"
3. You'll be directed to your dashboard

### Forgot Password
1. Click "Forgot Password?" on the login page
2. Enter your registered email
3. A password reset link will be sent
4. Click the link and create a new password

### Admin Features
- Admin users see an additional "Administration Panel" on the dashboard
- Only users with role='admin' can access admin features

## Troubleshooting

### MySQL Connection Error
- Ensure MySQL is running
- Check MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD in .env
- Verify the database exists: `SHOW DATABASES;`

### Email Not Sending
- Verify MAIL credentials are correct
- For Gmail, use App Password (not your account password)
- Enable 2-Factor Authentication first
- Check spam folder

### ModuleNotFoundError
- Ensure virtual environment is activated
- Run: `pip install -r requirements.txt`

### Port Already in Use
- Change port in app.py: `app.run(port=5001)`
- Or kill the process using port 5000

## Security Recommendations

1. **Change SECRET_KEY** in production
2. **Enable HTTPS** in production
3. **Use strong database passwords**
4. **Set DEBUG=False** in production
5. **Use environment variables** for sensitive data
6. **Regularly backup your database**
7. **Implement rate limiting** for login attempts
8. **Keep dependencies updated**

## Future Enhancements

- [ ] Two-factor authentication (2FA)
- [ ] Profile picture upload
- [ ] User profile management
- [ ] Email change with verification
- [ ] Password change functionality
- [ ] Login activity log
- [ ] Admin user management panel
- [ ] API endpoints

## Support

For issues or questions, please create an issue on GitHub.

## License

This project is part of the "No Room For Racism" initiative.

---
**© No Room For Racism 2026**