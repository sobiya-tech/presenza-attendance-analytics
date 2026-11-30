from datetime import datetime

import pandas as pd

from database.db import get_connection
from models.attendance_model import train_attendance_model


# ==========================================
# PRESENZA - STUDENT RISK PREDICTION
# ==========================================

def get_student_features(student_id, subject_id, target_date):
    """Prepare recent attendance features for prediction."""

    try:
        prediction_date = datetime.strptime(
            target_date,
            "%Y-%m-%d"
        )

    except (TypeError, ValueError) as error:
        raise ValueError(
            "Date must follow YYYY-MM-DD format."
        ) from error

    connection = get_connection()

    try:
        dataframe = pd.read_sql_query("""
            SELECT attendance_date, status
            FROM attendance
            WHERE student_id = ?
              AND subject_id = ?
              AND attendance_date < ?
            ORDER BY attendance_date ASC
        """, connection, params=(
            student_id,
            subject_id,
            target_date
        ))

    finally:
        connection.close()

    if len(dataframe) < 4:
        raise ValueError(
            "At least four previous attendance records are required."
        )

    history = dataframe["status"].tolist()

    attended = sum(
        status in ("Present", "Late")
        for status in history
    )

    recent_history = history[-5:]

    recent_attended = sum(
        status in ("Present", "Late")
        for status in recent_history
    )

    absent_streak = 0

    for status in reversed(history):
        if status == "Absent":
            absent_streak += 1
        else:
            break

    return {
        "total_classes": len(history),
        "attendance_percentage": (
            attended / len(history)
        ) * 100,
        "recent_attendance_percentage": (
            recent_attended / len(recent_history)
        ) * 100,
        "absent_streak": absent_streak,
        "day_of_week": prediction_date.weekday()
    }


def predict_attendance_risk(
    student_id,
    subject_id,
    target_date
):
    """Predict the probability of student absence."""

    features = get_student_features(
        student_id,
        subject_id,
        target_date
    )

    training_result = train_attendance_model()

    model = training_result["model"]

    input_data = pd.DataFrame(
        [features],
        columns=training_result["features"]
    )

    probabilities = model.predict_proba(input_data)[0]

    classes = list(model.classes_)

    absent_index = classes.index(1)

    absence_probability = float(
        probabilities[absent_index]
    )

    if absence_probability >= 0.70:
        risk_level = "High"

    elif absence_probability >= 0.40:
        risk_level = "Moderate"

    else:
        risk_level = "Low"

    return {
        "student_id": student_id,
        "subject_id": subject_id,
        "prediction_date": target_date,
        "absence_probability": round(
            absence_probability * 100, 2
        ),
        "risk_level": risk_level,
        "model_accuracy": training_result["accuracy"],
        "training_samples": (
            training_result["training_samples"]
        )
      }
