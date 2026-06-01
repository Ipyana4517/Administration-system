from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import re
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import config

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY

# Database Configuration
if config.USE_SQLITE:
    app.config['SQLALCHEMY_DATABASE_URI'] = config.SQLALCHEMY_DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db = SQLAlchemy(app)
else:
    # MySQL Configuration
    app.config['MYSQL_HOST'] = config.MYSQL_HOST
    app.config['MYSQL_USER'] = config.MYSQL_USER
    app.config['MYSQL_PASSWORD'] = config.MYSQL_PASSWORD
    app.config['MYSQL_DB'] = config.MYSQL_DB
    from flask_mysqldb import MySQL
    mysql = MySQL(app)

# ==================== DATABASE MODELS (SQLite) ====================

if config.USE_SQLITE:
    class User(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(100), unique=True, nullable=False)
        email = db.Column(db.String(100), unique=True, nullable=False)
        password = db.Column(db.String(255), nullable=False)
        role = db.Column(db.String(20), default='user')
        is_verified = db.Column(db.Boolean, default=False)
        verification_token = db.Column(db.String(255))
        created_at = db.Column(db.DateTime, default=datetime.now)
        updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    class EmailVerificationToken(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
        token = db.Column(db.String(255), unique=True, nullable=False)
        created_at = db.Column(db.DateTime, default=datetime.now)
        expires_at = db.Column(db.DateTime, nullable=False)
        used = db.Column(db.Boolean, default=False)

    class PasswordResetToken(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
        token = db.Column(db.String(255), unique=True, nullable=False)
        created_at = db.Column(db.DateTime, default=datetime.now)
        expires_at = db.Column(db.DateTime, nullable=False)
        used = db.Column(db.Boolean, default=False)

    class LoginHistory(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
        login_time = db.Column(db.DateTime, default=datetime.now)
        ip_address = db.Column(db.String(45))

# ==================== EMAIL FUNCTIONS ====================

def send_email(recipient_email, subject, html_content):
    """Send email using SMTP"""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = config.MAIL_FROM
        msg['To'] = recipient_email

        msg.attach(MIMEText(html_content, 'html'))

        with smtplib.SMTP(config.MAIL_SERVER, config.MAIL_PORT) as server:
            server.starttls()
            server.login(config.MAIL_USERNAME, config.MAIL_PASSWORD)
            server.send_message(msg)
        
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def send_verification_email(email, username, token):
    """Send email verification link"""
    verification_link = f"{config.APP_URL}/verify-email/{token}"
    subject = "No Room For Racism - Verify Your Email"
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #000; color: #fff; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .button {{ background-color: #007bff; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 20px 0; }}
            .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>NO ROOM FOR RACISM</h1>
            </div>
            <div class="content">
                <p>Hello {username},</p>
                <p>Thank you for registering! Please verify your email address by clicking the button below:</p>
                <a href="{verification_link}" class="button">Verify Email</a>
                <p>This link will expire in 24 hours.</p>
                <p>If you didn't create this account, please ignore this email.</p>
            </div>
            <div class="footer">
                <p>(c) No Room For Racism 2026</p>
            </div>
        </div>
    </body>
    </html>
    """
    return send_email(email, subject, html_content)

def send_password_reset_email(email, username, token):
    """Send password reset link"""
    reset_link = f"{config.APP_URL}/reset-password/{token}"
    subject = "No Room For Racism - Reset Your Password"
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #000; color: #fff; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .button {{ background-color: #ff6b6b; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 20px 0; }}
            .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>NO ROOM FOR RACISM</h1>
            </div>
            <div class="content">
                <p>Hello {username},</p>
                <p>We received a request to reset your password. Click the button below:</p>
                <a href="{reset_link}" class="button">Reset Password</a>
                <p>This link will expire in 1 hour.</p>
                <p>If you didn't request this, please ignore this email.</p>
            </div>
            <div class="footer">
                <p>(c) No Room For Racism 2026</p>
            </div>
        </div>
    </body>
    </html>
    """
    return send_email(email, subject, html_content)

# ==================== VALIDATION FUNCTIONS ====================

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[!@#$%^&*()_+\-=\[\]{};:\'",./<>?\\|`~]', password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is valid"

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Home page"""
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            flash('Email and password are required', 'error')
            return redirect(url_for('login'))

        if config.USE_SQLITE:
            user = User.query.filter_by(email=email).first()
            user_dict = {'id': user.id, 'username': user.username, 'password': user.password, 'role': user.role, 'is_verified': user.is_verified} if user else None
        else:
            import MySQLdb.cursors
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            user_dict = cursor.fetchone()
            cursor.close()

        if user_dict and check_password_hash(user_dict['password'], password):
            if not user_dict['is_verified']:
                flash('Please verify your email before logging in', 'warning')
                return redirect(url_for('login'))
            
            session['loggedin'] = True
            session['id'] = user_dict['id']
            session['username'] = user_dict['username']
            session['role'] = user_dict['role']
            
            if config.USE_SQLITE:
                login_record = LoginHistory(user_id=user_dict['id'], ip_address=request.remote_addr)
                db.session.add(login_record)
                db.session.commit()
            else:
                import MySQLdb.cursors
                cursor = mysql.connection.cursor()
                cursor.execute(
                    'INSERT INTO login_history (user_id, ip_address) VALUES (%s, %s)',
                    (user_dict['id'], request.remote_addr)
                )
                mysql.connection.commit()
                cursor.close()
            
            flash(f'Welcome back, {session["username"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not all([username, email, password, confirm_password]):
            flash('All fields are required', 'error')
            return redirect(url_for('register'))

        if not validate_email(email):
            flash('Invalid email address', 'error')
            return redirect(url_for('register'))

        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return redirect(url_for('register'))

        is_valid, message = validate_password(password)
        if not is_valid:
            flash(message, 'error')
            return redirect(url_for('register'))

        if config.USE_SQLITE:
            existing_user = User.query.filter((User.email == email) | (User.username == username)).first()
            if existing_user:
                flash('Email or username already exists', 'error')
                return redirect(url_for('register'))
            
            verification_token = secrets.token_urlsafe(32)
            hashed_password = generate_password_hash(password)
            
            try:
                new_user = User(
                    username=username,
                    email=email,
                    password=hashed_password,
                    verification_token=verification_token
                )
                db.session.add(new_user)
                db.session.commit()
                
                expires_at = datetime.now() + timedelta(hours=24)
                token_record = EmailVerificationToken(
                    user_id=new_user.id,
                    token=verification_token,
                    expires_at=expires_at
                )
                db.session.add(token_record)
                db.session.commit()
                
                if send_verification_email(email, username, verification_token):
                    flash('Registration successful! Please check your email to verify your account.', 'success')
                else:
                    flash('Registration successful but verification email could not be sent. Please contact support.', 'warning')
                
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error during registration: {str(e)}', 'error')
        else:
            import MySQLdb.cursors
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute('SELECT * FROM users WHERE email = %s OR username = %s', (email, username))
            existing_user = cursor.fetchone()

            if existing_user:
                flash('Email or username already exists', 'error')
                cursor.close()
                return redirect(url_for('register'))

            verification_token = secrets.token_urlsafe(32)
            hashed_password = generate_password_hash(password)

            try:
                cursor.execute(
                    'INSERT INTO users (username, email, password, verification_token, role) VALUES (%s, %s, %s, %s, %s)',
                    (username, email, hashed_password, verification_token, 'user')
                )
                mysql.connection.commit()
                user_id = cursor.lastrowid

                expires_at = datetime.now() + timedelta(hours=24)
                cursor.execute(
                    'INSERT INTO email_verification_tokens (user_id, token, expires_at) VALUES (%s, %s, %s)',
                    (user_id, verification_token, expires_at)
                )
                mysql.connection.commit()
                cursor.close()

                if send_verification_email(email, username, verification_token):
                    flash('Registration successful! Please check your email to verify your account.', 'success')
                    return redirect(url_for('login'))
                else:
                    flash('Registration successful but verification email could not be sent.', 'warning')
                    return redirect(url_for('login'))

            except Exception as e:
                mysql.connection.rollback()
                flash(f'Error during registration: {str(e)}', 'error')
                cursor.close()

    return render_template('register.html')

@app.route('/verify-email/<token>')
def verify_email(token):
    """Verify email with token"""
    if config.USE_SQLITE:
        token_record = EmailVerificationToken.query.filter_by(token=token, used=False).first()
        
        if not token_record:
            flash('Invalid or expired verification link', 'error')
            return redirect(url_for('login'))
        
        if token_record.expires_at < datetime.now():
            flash('Verification link has expired', 'error')
            return redirect(url_for('login'))
        
        user = User.query.get(token_record.user_id)
        user.is_verified = True
        token_record.used = True
        db.session.commit()
    else:
        import MySQLdb.cursors
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM email_verification_tokens WHERE token = %s AND used = FALSE', (token,))
        token_record = cursor.fetchone()

        if not token_record:
            flash('Invalid or expired verification link', 'error')
            cursor.close()
            return redirect(url_for('login'))

        if datetime.strptime(str(token_record['expires_at']), '%Y-%m-%d %H:%M:%S') < datetime.now():
            flash('Verification link has expired', 'error')
            cursor.close()
            return redirect(url_for('login'))

        user_id = token_record['user_id']
        cursor.execute('UPDATE users SET is_verified = TRUE WHERE id = %s', (user_id,))
        cursor.execute('UPDATE email_verification_tokens SET used = TRUE WHERE id = %s', (token_record['id'],))
        mysql.connection.commit()
        cursor.close()

    flash('Email verified successfully! You can now login.', 'success')
    return redirect(url_for('login'))

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Forgot password page"""
    if request.method == 'POST':
        email = request.form.get('email')

        if not email:
            flash('Email is required', 'error')
            return redirect(url_for('forgot_password'))

        if config.USE_SQLITE:
            user = User.query.filter_by(email=email).first()
            if user:
                reset_token = secrets.token_urlsafe(32)
                expires_at = datetime.now() + timedelta(hours=1)
                token_record = PasswordResetToken(
                    user_id=user.id,
                    token=reset_token,
                    expires_at=expires_at
                )
                db.session.add(token_record)
                db.session.commit()
                send_password_reset_email(email, user.username, reset_token)
        else:
            import MySQLdb.cursors
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            user = cursor.fetchone()

            if user:
                reset_token = secrets.token_urlsafe(32)
                expires_at = datetime.now() + timedelta(hours=1)

                cursor.execute(
                    'INSERT INTO password_reset_tokens (user_id, token, expires_at) VALUES (%s, %s, %s)',
                    (user['id'], reset_token, expires_at)
                )
                mysql.connection.commit()
                send_password_reset_email(email, user['username'], reset_token)
            
            cursor.close()

        flash('If an account exists with this email, you will receive a password reset link.', 'info')
        return redirect(url_for('login'))

    return render_template('forgot_password.html')

@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Reset password with token"""
    if config.USE_SQLITE:
        token_record = PasswordResetToken.query.filter_by(token=token, used=False).first()
        
        if not token_record:
            flash('Invalid or expired reset link', 'error')
            return redirect(url_for('login'))
        
        if token_record.expires_at < datetime.now():
            flash('Reset link has expired', 'error')
            return redirect(url_for('login'))
        
        if request.method == 'POST':
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')

            if not password or not confirm_password:
                flash('All fields are required', 'error')
                return redirect(url_for('reset_password', token=token))

            if password != confirm_password:
                flash('Passwords do not match', 'error')
                return redirect(url_for('reset_password', token=token))

            is_valid, message = validate_password(password)
            if not is_valid:
                flash(message, 'error')
                return redirect(url_for('reset_password', token=token))

            hashed_password = generate_password_hash(password)
            user = User.query.get(token_record.user_id)
            user.password = hashed_password
            token_record.used = True
            db.session.commit()

            flash('Password reset successful! You can now login with your new password.', 'success')
            return redirect(url_for('login'))
    else:
        import MySQLdb.cursors
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM password_reset_tokens WHERE token = %s AND used = FALSE', (token,))
        token_record = cursor.fetchone()

        if not token_record:
            flash('Invalid or expired reset link', 'error')
            cursor.close()
            return redirect(url_for('login'))

        if datetime.strptime(str(token_record['expires_at']), '%Y-%m-%d %H:%M:%S') < datetime.now():
            flash('Reset link has expired', 'error')
            cursor.close()
            return redirect(url_for('login'))

        if request.method == 'POST':
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')

            if not password or not confirm_password:
                flash('All fields are required', 'error')
                return redirect(url_for('reset_password', token=token))

            if password != confirm_password:
                flash('Passwords do not match', 'error')
                return redirect(url_for('reset_password', token=token))

            is_valid, message = validate_password(password)
            if not is_valid:
                flash(message, 'error')
                return redirect(url_for('reset_password', token=token))

            hashed_password = generate_password_hash(password)
            user_id = token_record['user_id']

            cursor.execute('UPDATE users SET password = %s WHERE id = %s', (hashed_password, user_id))
            cursor.execute('UPDATE password_reset_tokens SET used = TRUE WHERE id = %s', (token_record['id'],))
            mysql.connection.commit()
            cursor.close()

            flash('Password reset successful! You can now login with your new password.', 'success')
            return redirect(url_for('login'))
        
        cursor.close()

    return render_template('reset_password.html', token=token)

@app.route('/dashboard')
def dashboard():
    """User dashboard"""
    if 'loggedin' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))

    if config.USE_SQLITE:
        user = User.query.get(session['id'])
    else:
        import MySQLdb.cursors
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM users WHERE id = %s', (session['id'],))
        user = cursor.fetchone()
        cursor.close()

    return render_template('dashboard.html', user=user)

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('login'))

@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    return render_template('500.html'), 500

if __name__ == '__main__':
    if config.USE_SQLITE:
        with app.app_context():
            db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
