import os

from flask import Flask, jsonify
from flask_cors import CORS

from config import PROJECT_NAME, PROJECT_VERSION
from database.db import initialize_database

from api.students import student_bp
from api.faculty import faculty_bp
from api.subjects import subject_bp
from api.attendance import attendance_bp
from api.analytics import analytics_bp
from api.predictions import prediction_bp


# ==========================================
# PRESENZA - MAIN APPLICATION
# ==========================================

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

CORS(app)


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

initialize_database()


# ==========================================
# API REGISTRATION
# ==========================================

app.register_blueprint(student_bp)
app.register_blueprint(faculty_bp)
app.register_blueprint(subject_bp)
app.register_blueprint(attendance_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(prediction_bp)


# ==========================================
# APPLICATION ROUTES
# ==========================================

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "success": True,
        "application": PROJECT_NAME,
        "version": PROJECT_VERSION,
        "message": "PRESENZA API is running."
    }), 200


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "success": True,
        "status": "healthy",
        "application": PROJECT_NAME
    }), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Requested resource not found."
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Internal server error."
    }), 500


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
