
import os
import sqlite3
import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from flask import Blueprint, request, jsonify, session
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import get_connection

auth = Blueprint("auth", __name__)


# ==========================================
# GMAIL SMTP CONFIGURATION
# ==========================================

def send_otp_email(receiver_email, otp):

    sender_email = os.getenv("ECOQUEST_EMAIL")
    app_password = os.getenv("ECOQUEST_APP_PASSWORD")

    if not sender_email or not app_password:
        raise RuntimeError("Gmail configuration is missing.")

    message = EmailMessage()

    message["Subject"] = "EcoQuest - Password Reset OTP"
    message["From"] = sender_email
    message["To"] = receiver_email

    message.set_content(f"""
Hello EcoQuest User!

Your password reset verification code is:

{otp}

This OTP expires in 5 minutes.

If you did not request a password reset, you can ignore this email.

Thank you,
EcoQuest Team
""")

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        timeout=20
    ) as server:

        server.login(sender_email, app_password.replace(" ", ""))
        server.send_message(message)


# ==========================================
# USER REGISTRATION
# ==========================================

@auth.route("/api/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not username or not email or not password:
        return jsonify({
            "success": False,
            "message": "All fields are required."
        }), 400

    if len(username) < 3 or len(username) > 30:
        return jsonify({
            "success": False,
            "field": "username",
            "message": "Username must contain 3 to 30 characters."
        }), 400

    if len(email) > 254 or "@" not in email:
        return jsonify({
            "success": False,
            "field": "email",
            "message": "Please enter a valid email address."
        }), 400

    if len(password) < 8:
        return jsonify({
            "success": False,
            "field": "password",
            "message": "Password must contain at least 8 characters."
        }), 400

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE username = ? COLLATE NOCASE",
            (username,)
        )

        if cursor.fetchone():
            return jsonify({
                "success": False,
                "field": "username",
                "message": "This username is already taken. Please choose another."
            }), 409

        cursor.execute(
            "SELECT id FROM users WHERE email = ? COLLATE NOCASE",
            (email,)
        )

        if cursor.fetchone():
            return jsonify({
                "success": False,
                "field": "email",
                "message": "This email is already registered. Please use another."
            }), 409

        password_hash = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
        """, (username, email, password_hash))

        connection.commit()

        user_id = cursor.lastrowid

        session.clear()
        session["user_id"] = user_id

        return jsonify({
            "success": True,
            "message": "Registration successful!",
            "user": {
                "id": user_id,
                "username": username,
                "email": email
            }
        }), 201

    except sqlite3.IntegrityError:
        connection.rollback()

        return jsonify({
            "success": False,
            "message": "Username or email already exists."
        }), 409

    except Exception:
        connection.rollback()

        return jsonify({
            "success": False,
            "message": "Registration failed. Please try again."
        }), 500

    finally:
        connection.close()


# ==========================================
# USER LOGIN
# ==========================================

@auth.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required."
        }), 400

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, username, email, password_hash, total_xp
            FROM users
            WHERE email = ? COLLATE NOCASE
        """, (email,))

        user = cursor.fetchone()

        if user is None or not check_password_hash(
            user["password_hash"], password
        ):
            return jsonify({
                "success": False,
                "message": "Invalid email or password."
            }), 401

        session.clear()
        session["user_id"] = user["id"]

        return jsonify({
            "success": True,
            "message": "Login successful!",
            "user": {
                "id": user["id"],
                "username": user["username"],
                "email": user["email"],
                "total_xp": user["total_xp"]
            }
        }), 200

    finally:
        connection.close()


# ==========================================
# FORGOT PASSWORD - SEND OTP
# ==========================================

@auth.route("/api/forgot-password", methods=["POST"])
def forgot_password():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()

    if not email:
        return jsonify({
            "success": False,
            "message": "Please enter your email address."
        }), 400

    generic_message = (
        "If an account exists for this email, "
        "a password reset code will be sent."
    )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, email
            FROM users
            WHERE email = ? COLLATE NOCASE
        """, (email,))

        user = cursor.fetchone()

        # Do not reveal whether an account exists.
        if user is None:
            return jsonify({
                "success": True,
                "message": generic_message
            }), 200

        user_id = user["id"]

        # Allow at most one OTP request per minute.
        cursor.execute("""
            SELECT id
            FROM password_reset_otps
            WHERE user_id = ?
            AND created_at > datetime('now', '-60 seconds')
            ORDER BY id DESC
            LIMIT 1
        """, (user_id,))

        if cursor.fetchone():
            return jsonify({
                "success": True,
                "message": generic_message
            }), 200

        # Generate a six-digit OTP.
        otp = f"{secrets.randbelow(1000000):06d}"

        otp_hash = generate_password_hash(otp)

        expires_at = (
            datetime.now(timezone.utc) + timedelta(minutes=5)
        ).strftime("%Y-%m-%d %H:%M:%S")

        # Invalidate previous unused OTPs.
        cursor.execute("""
            UPDATE password_reset_otps
            SET used = 1
            WHERE user_id = ? AND used = 0
        """, (user_id,))

        cursor.execute("""
            INSERT INTO password_reset_otps
            (user_id, otp_hash, expires_at)
            VALUES (?, ?, ?)
        """, (user_id, otp_hash, expires_at))

        otp_record_id = cursor.lastrowid

        connection.commit()

        # Send the OTP email.
        try:
            send_otp_email(user["email"], otp)

        except Exception:
            cursor.execute("""
                DELETE FROM password_reset_otps
                WHERE id = ?
            """, (otp_record_id,))

            connection.commit()

            return jsonify({
                "success": False,
                "message": "Unable to send the email right now. Please try again later."
            }), 503

        return jsonify({
            "success": True,
            "message": generic_message
        }), 200

    finally:
        connection.close()


# ==========================================
# VERIFY OTP
# ==========================================

@auth.route("/api/verify-otp", methods=["POST"])
def verify_otp():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    otp = data.get("otp", "").strip()

    if not email or len(otp) != 6 or not otp.isdigit():
        return jsonify({
            "success": False,
            "message": "Please enter a valid six-digit OTP."
        }), 400

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id
            FROM users
            WHERE email = ? COLLATE NOCASE
        """, (email,))

        user = cursor.fetchone()

        if user is None:
            return jsonify({
                "success": False,
                "message": "Invalid or expired OTP."
            }), 400

        user_id = user["id"]

        cursor.execute("""
            SELECT id, otp_hash
            FROM password_reset_otps
            WHERE user_id = ?
            AND used = 0
            AND attempts < 5
            AND expires_at > CURRENT_TIMESTAMP
            ORDER BY id DESC
            LIMIT 1
        """, (user_id,))

        otp_record = cursor.fetchone()

        if otp_record is None:
            return jsonify({
                "success": False,
                "message": "Invalid or expired OTP."
            }), 400

        if not check_password_hash(otp_record["otp_hash"], otp):

            cursor.execute("""
                UPDATE password_reset_otps
                SET attempts = attempts + 1
                WHERE id = ?
            """, (otp_record["id"],))

            connection.commit()

            return jsonify({
                "success": False,
                "message": "Incorrect OTP. Please try again."
            }), 400

        # OTP is valid: mark it as used.
        cursor.execute("""
            UPDATE password_reset_otps
            SET used = 1
            WHERE id = ?
        """, (otp_record["id"],))

        connection.commit()

        # Authorize password reset in this browser session.
        session.clear()
        session["password_reset_user_id"] = user_id
        session["password_reset_time"] = datetime.now(
            timezone.utc
        ).timestamp()

        return jsonify({
            "success": True,
            "message": "OTP verified successfully."
        }), 200

    finally:
        connection.close()


# ==========================================
# RESET PASSWORD
# ==========================================

@auth.route("/api/reset-password", methods=["POST"])
def reset_password():

    user_id = session.get("password_reset_user_id")
    verified_time = session.get("password_reset_time")

    if not user_id or not verified_time:
        return jsonify({
            "success": False,
            "message": "Please verify your OTP first."
        }), 401

    # Reset authorization expires after 10 minutes.
    if datetime.now(timezone.utc).timestamp() - verified_time > 600:
        session.clear()

        return jsonify({
            "success": False,
            "message": "Your reset session expired. Please request a new OTP."
        }), 401

    data = request.get_json(silent=True) or {}

    new_password = data.get("password", "")

    if len(new_password) < 8:
        return jsonify({
            "success": False,
            "message": "Password must contain at least 8 characters."
        }), 400

    password_hash = generate_password_hash(new_password)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE users
            SET password_hash = ?
            WHERE id = ?
        """, (password_hash, user_id))

        if cursor.rowcount == 0:
            session.clear()

            return jsonify({
                "success": False,
                "message": "User account not found."
            }), 404

        connection.commit()

        # Invalidate any other unused OTPs.
        cursor.execute("""
            UPDATE password_reset_otps
            SET used = 1
            WHERE user_id = ?
        """, (user_id,))

        connection.commit()

        session.clear()

        return jsonify({
            "success": True,
            "message": "Password reset successfully. Please log in."
        }), 200

    finally:
        connection.close()


# ==========================================
# CURRENT LOGGED-IN USER
# ==========================================

@auth.route("/api/me", methods=["GET"])
def current_user():

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in."
        }), 401

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, username, email, total_xp
            FROM users
            WHERE id = ?
        """, (user_id,))

        user = cursor.fetchone()

        if user is None:
            session.clear()

            return jsonify({
                "success": False,
                "message": "User not found."
            }), 404

        return jsonify({
            "success": True,
            "user": dict(user)
        }), 200

    finally:
        connection.close()


# ==========================================
# USER LOGOUT
# ==========================================

@auth.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "success": True,
        "message": "Logged out successfully."
    }), 200
