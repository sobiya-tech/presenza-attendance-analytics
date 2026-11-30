from flask import Blueprint, request, jsonify

from services.subject_service import (
    create_subject,
    get_all_subjects,
    get_subject_by_id,
    search_subjects,
    update_subject,
    delete_subject
)


# ==========================================
# PRESENZA - SUBJECT API
# ==========================================

subject_bp = Blueprint(
    "subjects",
    __name__,
    url_prefix="/api/subjects"
)


@subject_bp.route("/", methods=["POST"])
def add_subject():
    """Create a new subject."""

    data = request.get_json(silent=True) or {}

    try:
        subject_id = create_subject(
            subject_code=data.get("subject_code"),
            subject_name=data.get("subject_name"),
            faculty_id=data.get("faculty_id")
        )

        return jsonify({
            "success": True,
            "message": "Subject created successfully.",
            "subject_id": subject_id
        }), 201

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@subject_bp.route("/", methods=["GET"])
def list_subjects():
    """Retrieve all subjects or search."""

    keyword = request.args.get("search")

    if keyword:
        subjects = search_subjects(keyword)
    else:
        subjects = get_all_subjects()

    return jsonify({
        "success": True,
        "count": len(subjects),
        "subjects": subjects
    }), 200


@subject_bp.route("/<int:subject_id>", methods=["GET"])
def subject_details(subject_id):
    """Retrieve a subject by ID."""

    subject = get_subject_by_id(subject_id)

    if not subject:
        return jsonify({
            "success": False,
            "error": "Subject not found."
        }), 404

    return jsonify({
        "success": True,
        "subject": subject
    }), 200


@subject_bp.route("/<int:subject_id>", methods=["PUT"])
def edit_subject(subject_id):
    """Update subject information."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "success": False,
            "error": "Valid update information is required."
        }), 400

    try:
        updated = update_subject(
            subject_id,
            **data
        )

        if not updated:
            return jsonify({
                "success": False,
                "error": "Subject not found."
            }), 404

        return jsonify({
            "success": True,
            "message": "Subject updated successfully."
        }), 200

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@subject_bp.route("/<int:subject_id>", methods=["DELETE"])
def remove_subject(subject_id):
    """Delete a subject."""

    deleted = delete_subject(subject_id)

    if not deleted:
        return jsonify({
            "success": False,
            "error": "Subject not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Subject deleted successfully."
    }), 200
