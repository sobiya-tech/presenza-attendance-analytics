from flask import Blueprint, jsonify

from config import MINIMUM_ATTENDANCE

from services.analytics_service import (
    get_dashboard_summary,
    get_student_attendance_analytics,
    get_subject_attendance_analytics,
    get_attendance_shortage_students
)


# ==========================================
# PRESENZA - ANALYTICS API
# ==========================================

analytics_bp = Blueprint(
    "analytics",
    __name__,
    url_prefix="/api/analytics"
)


@analytics_bp.route("/dashboard", methods=["GET"])
def dashboard_analytics():
    """Retrieve overall dashboard statistics."""

    summary = get_dashboard_summary()

    return jsonify({
        "success": True,
        "analytics": summary
    }), 200


@analytics_bp.route("/student/<int:student_id>", methods=["GET"])
def student_analytics(student_id):
    """Retrieve student-wise attendance analytics."""

    results = get_student_attendance_analytics(student_id)

    return jsonify({
        "success": True,
        "count": len(results),
        "student_analytics": results
    }), 200


@analytics_bp.route("/subject/<int:subject_id>", methods=["GET"])
def subject_analytics(subject_id):
    """Retrieve subject-wise attendance analytics."""

    results = get_subject_attendance_analytics(subject_id)

    return jsonify({
        "success": True,
        "count": len(results),
        "subject_analytics": results
    }), 200


@analytics_bp.route("/shortage", methods=["GET"])
def attendance_shortage():
    """Retrieve students below minimum attendance."""

    results = get_attendance_shortage_students()

    return jsonify({
        "success": True,
        "count": len(results),
        "minimum_attendance": MINIMUM_ATTENDANCE,
        "shortage_students": results
    }), 200
