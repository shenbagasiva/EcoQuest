
import os
import sys
import sqlite3
import secrets
from pathlib import Path

from flask import Flask, jsonify

# Locate project folders
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent

# Allow Python to find backend modules
sys.path.insert(0, str(BACKEND_DIR))

from database import initialize_database, get_connection
from auth import auth

# Create Flask application
app = Flask(
    __name__,
    static_folder=str(PROJECT_DIR),
    static_url_path=""
)

# Configure sessions
app.secret_key = os.getenv("ECOQUEST_SECRET_KEY") or secrets.token_hex(32)

# Register authentication routes
app.register_blueprint(auth)

# Initialize database
initialize_database()


@app.route("/")
def home():
    return app.send_static_file("index.html")


@app.route("/api/status")
def status():
    return jsonify({
        "status": "success",
        "message": "EcoQuest backend is running",
        "version": "1.0"
    })


@app.route("/api/database")
def database_status():
    try:
        connection = get_connection()
        connection.execute("SELECT 1")
        connection.close()

        return jsonify({
            "status": "success",
            "message": "Database connected"
        })

    except sqlite3.Error:
        return jsonify({
            "status": "error",
            "message": "Database connection failed"
        }), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
