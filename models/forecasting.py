from database.db import get_connection
from config import MINIMUM_ATTENDANCE


# ==========================================
# PRESENZA - ATTENDANCE FORECASTING
# ==========================================

def forecast_attendance(
    student_id,
    subject_id,
    upcoming_classes=5
):
    """Forecast attendance percentage for upcoming classes."""

    try:
        upcoming_classes = int(upcoming_classes)

        if not 1 <= upcoming_classes <= 100:
            raise ValueError()

    except (TypeError, ValueError) as error:
        raise ValueError(
            "Upcoming classes must be between 1 and 100."
        ) from error

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_classes,

                SUM(
                    CASE
                        WHEN status IN ('Present', 'Late')
                        THEN 1
                        ELSE 0
                    END
                ) AS attended_classes

            FROM attendance

            WHERE student_id = ?
              AND subject_id = ?
        """, (student_id, subject_id))

        result = cursor.fetchone()

        total_classes = result["total_classes"]
        attended_classes = result["attended_classes"] or 0

    finally:
        connection.close()

    if total_classes == 0:
        raise ValueError(
            "No attendance history available for forecasting."
        )

    current_percentage = round(
        (attended_classes / total_classes) * 100,
        2
    )

    projected_percentage = round(
        (
            (attended_classes + upcoming_classes)
            / (total_classes + upcoming_classes)
        ) * 100,
        2
    )

    required_classes = 0

    if current_percentage < MINIMUM_ATTENDANCE:

        while True:
            future_percentage = (
                (attended_classes + required_classes)
                / (total_classes + required_classes)
            ) * 100

            if future_percentage >= MINIMUM_ATTENDANCE:
                break

            required_classes += 1

    return {
        "student_id": student_id,
        "subject_id": subject_id,
        "total_classes": total_classes,
        "attended_classes": attended_classes,
        "current_percentage": current_percentage,
        "upcoming_classes": upcoming_classes,
        "projected_percentage": projected_percentage,
        "required_classes_to_reach_75_percent": required_classes,
        "minimum_attendance": MINIMUM_ATTENDANCE
    }
