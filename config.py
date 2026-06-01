import os
from dotenv import load_dotenv

load_dotenv()

# Flask Configuration
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-this')
DEBUG = os.getenv('DEBUG', True)

# MySQL Configuration
MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
MYSQL_DB = os.getenv('MYSQL_DB', 'administration_system')

# Email Configuration
MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', True)
MAIL_USERNAME = os.getenv('MAIL_USERNAME', 'your-email@gmail.com')
MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', 'your-app-password')
MAIL_FROM = os.getenv('MAIL_FROM', 'noreply@noroomforracism.com')

# Application Settings
APP_URL = os.getenv('APP_URL', 'http://localhost:5000')
TOKEN_EXPIRY = int(os.getenv('TOKEN_EXPIRY', 3600))  # 1 hour