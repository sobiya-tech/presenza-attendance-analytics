from flask import Blueprint, request, jsonify

from models.risk_prediction import predict_attendance_risk
from models.forecasting import forecast_attendance


# ==========================================
# PRESENZA - MACHINE LEARNING PREDICTION API
# ==========================================

prediction_bp = Blueprint(
    "predictions",
    __name__,
    url_prefix="/api/predictions"
)


@prediction_bp.route("/risk", methods=["POST"])
def attendance_risk():
    """Predict student absence risk."""

    data = request.get_json(silent=True) or {}

    try:
        student_id = int(data.get("student_id"))
        subject_id = int(data.get("subject_id"))
        target_date = data.get("target_date")

        if not target_date:
            raise ValueError("Prediction date is required.")

        result = predict_attendance_risk(
            student_id,
            subject_id,
            target_date
        )

        return jsonify({
            "success": True,
            "prediction": result
        }), 200

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@prediction_bp.route("/forecast", methods=["POST"])
def attendance_forecast():
    """Forecast future attendance percentage."""

    data = request.get_json(silent=True) or {}

    try:
        student_id = int(data.get("student_id"))
        subject_id = int(data.get("subject_id"))

        upcoming_classes = data.get(
            "upcoming_classes", 5
        )

        result = forecast_attendance(
            student_id,
            subject_id,
            upcoming_classes
        )

        return jsonify({
            "success": True,
            "forecast": result
        }), 200

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400
