from flask import Blueprint, request, jsonify

from services.attendance_service import (
    mark_attendance,
    get_attendance_by_date,
    get_student_attendance,
    get_subject_attendance,
    delete_attendance
)


# ==========================================
# PRESENZA - ATTENDANCE API
# ==========================================

attendance_bp = Blueprint(
    "attendance",
    __name__,
    url_prefix="/api/attendance"
)


@attendance_bp.route("/", methods=["POST"])
def add_attendance():
    """Mark attendance for a student."""

    data = request.get_json(silent=True) or {}

    try:
        mark_attendance(
            student_id=data.get("student_id"),
            subject_id=data.get("subject_id"),
            attendance_date=data.get("attendance_date"),
            status=data.get("status")
        )

        return jsonify({
            "success": True,
            "message": "Attendance saved successfully."
        }), 201

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@attendance_bp.route("/", methods=["GET"])
def list_attendance():
    """Get attendance records by date."""

    attendance_date = request.args.get("date")
    subject_id = request.args.get("subject_id", type=int)

    if not attendance_date:
        return jsonify({
            "success": False,
            "error": "Attendance date is required."
        }), 400

    records = get_attendance_by_date(
        attendance_date,
        subject_id
    )

    return jsonify({
        "success": True,
        "count": len(records),
        "attendance": records
    }), 200


@attendance_bp.route("/student/<int:student_id>", methods=["GET"])
def student_attendance(student_id):
    """Get attendance history of a student."""

    subject_id = request.args.get("subject_id", type=int)

    records = get_student_attendance(
        student_id,
        subject_id
    )

    return jsonify({
        "success": True,
        "count": len(records),
        "attendance": records
    }), 200


@attendance_bp.route("/subject/<int:subject_id>", methods=["GET"])
def subject_attendance(subject_id):
    """Get attendance records for a subject."""

    records = get_subject_attendance(subject_id)

    return jsonify({
        "success": True,
        "count": len(records),
        "attendance": records
    }), 200


@attendance_bp.route("/<int:attendance_id>", methods=["DELETE"])
def remove_attendance(attendance_id):
    """Delete an attendance record."""

    deleted = delete_attendance(attendance_id)

    if not deleted:
        return jsonify({
            "success": False,
            "error": "Attendance record not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Attendance record deleted successfully."
    }), 200
