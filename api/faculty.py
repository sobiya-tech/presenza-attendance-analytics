from flask import Blueprint, request, jsonify

from services.faculty_service import (
    create_faculty,
    get_all_faculty,
    get_faculty_by_id,
    search_faculty,
    update_faculty,
    delete_faculty
)


# ==========================================
# PRESENZA - FACULTY API
# ==========================================

faculty_bp = Blueprint(
    "faculty",
    __name__,
    url_prefix="/api/faculty"
)


@faculty_bp.route("/", methods=["POST"])
def add_faculty():
    """Register a new faculty member."""

    data = request.get_json(silent=True) or {}

    try:
        faculty_id = create_faculty(
            faculty_name=data.get("faculty_name"),
            email=data.get("email"),
            department=data.get("department")
        )

        return jsonify({
            "success": True,
            "message": "Faculty registered successfully.",
            "faculty_id": faculty_id
        }), 201

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@faculty_bp.route("/", methods=["GET"])
def list_faculty():
    """Retrieve all faculty members or search."""

    keyword = request.args.get("search")

    if keyword:
        faculty = search_faculty(keyword)
    else:
        faculty = get_all_faculty()

    return jsonify({
        "success": True,
        "count": len(faculty),
        "faculty": faculty
    }), 200


@faculty_bp.route("/<int:faculty_id>", methods=["GET"])
def faculty_details(faculty_id):
    """Retrieve faculty details by ID."""

    faculty = get_faculty_by_id(faculty_id)

    if not faculty:
        return jsonify({
            "success": False,
            "error": "Faculty member not found."
        }), 404

    return jsonify({
        "success": True,
        "faculty": faculty
    }), 200


@faculty_bp.route("/<int:faculty_id>", methods=["PUT"])
def edit_faculty(faculty_id):
    """Update faculty information."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "success": False,
            "error": "Valid update information is required."
        }), 400

    try:
        updated = update_faculty(
            faculty_id,
            **data
        )

        if not updated:
            return jsonify({
                "success": False,
                "error": "Faculty member not found."
            }), 404

        return jsonify({
            "success": True,
            "message": "Faculty updated successfully."
        }), 200

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@faculty_bp.route("/<int:faculty_id>", methods=["DELETE"])
def remove_faculty(faculty_id):
    """Delete a faculty member."""

    deleted = delete_faculty(faculty_id)

    if not deleted:
        return jsonify({
            "success": False,
            "error": "Faculty member not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Faculty deleted successfully."
    }), 200
