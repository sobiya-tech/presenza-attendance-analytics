from flask import Blueprint, request, jsonify

from services.student_service import (
    create_student,
    get_all_students,
    get_student_by_id,
    search_students,
    update_student,
    delete_student
)


# ==========================================
# PRESENZA - STUDENT API
# ==========================================

student_bp = Blueprint(
    "students",
    __name__,
    url_prefix="/api/students"
)


@student_bp.route("/", methods=["POST"])
def add_student():
    """Register a new student."""

    data = request.get_json(silent=True) or {}

    try:
        student_id = create_student(
            register_number=data.get("register_number"),
            full_name=data.get("full_name"),
            department=data.get("department"),
            semester=data.get("semester"),
            email=data.get("email"),
            section=data.get("section")
        )

        return jsonify({
            "success": True,
            "message": "Student registered successfully.",
            "student_id": student_id
        }), 201

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@student_bp.route("/", methods=["GET"])
def list_students():
    """Retrieve all students or search students."""

    keyword = request.args.get("search")

    if keyword:
        students = search_students(keyword)
    else:
        students = get_all_students()

    return jsonify({
        "success": True,
        "count": len(students),
        "students": students
    }), 200


@student_bp.route("/<int:student_id>", methods=["GET"])
def student_details(student_id):
    """Retrieve a student by ID."""

    student = get_student_by_id(student_id)

    if not student:
        return jsonify({
            "success": False,
            "error": "Student not found."
        }), 404

    return jsonify({
        "success": True,
        "student": student
    }), 200


@student_bp.route("/<int:student_id>", methods=["PUT"])
def edit_student(student_id):
    """Update student information."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "success": False,
            "error": "Valid update information is required."
        }), 400

    try:
        updated = update_student(
            student_id,
            **data
        )

        if not updated:
            return jsonify({
                "success": False,
                "error": "Student not found."
            }), 404

        return jsonify({
            "success": True,
            "message": "Student updated successfully."
        }), 200

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@student_bp.route("/<int:student_id>", methods=["DELETE"])
def remove_student(student_id):
    """Delete a student."""

    deleted = delete_student(student_id)

    if not deleted:
        return jsonify({
            "success": False,
            "error": "Student not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Student deleted successfully."
    }), 200
