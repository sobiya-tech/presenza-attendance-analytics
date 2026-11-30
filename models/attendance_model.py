import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from database.db import get_connection


# ==========================================
# PRESENZA - ATTENDANCE PREDICTION MODEL
# ==========================================

def prepare_training_data():
    """Prepare historical attendance data for ML training."""

    connection = get_connection()

    try:
        dataframe = pd.read_sql_query("""
            SELECT
                student_id,
                subject_id,
                attendance_date,
                status
            FROM attendance
            ORDER BY student_id, subject_id, attendance_date
        """, connection)

    finally:
        connection.close()

    if dataframe.empty:
        raise ValueError("No attendance records available.")

    dataframe["attendance_date"] = pd.to_datetime(
        dataframe["attendance_date"]
    )

    training_rows = []

    grouped = dataframe.groupby(
        ["student_id", "subject_id"]
    )

    for _, group in grouped:
        group = group.sort_values("attendance_date")

        history = []

        for _, record in group.iterrows():

            if len(history) >= 3:

                recent_history = history[-5:]

                total_classes = len(history)

                attended_classes = sum(
                    status in ("Present", "Late")
                    for status in history
                )

                recent_attendance = sum(
                    status in ("Present", "Late")
                    for status in recent_history
                )

                absent_streak = 0

                for status in reversed(history):
                    if status == "Absent":
                        absent_streak += 1
                    else:
                        break

                training_rows.append({
                    "total_classes": total_classes,
                    "attendance_percentage": (
                        attended_classes / total_classes
                    ) * 100,
                    "recent_attendance_percentage": (
                        recent_attendance / len(recent_history)
                    ) * 100,
                    "absent_streak": absent_streak,
                    "day_of_week": record["attendance_date"].dayofweek,
                    "target": int(record["status"] == "Absent")
                })

            history.append(record["status"])

    if not training_rows:
        raise ValueError(
            "Insufficient attendance history. "
            "At least four records per student-subject pair are needed."
        )

    return pd.DataFrame(training_rows)


def train_attendance_model():
    """Train a Random Forest attendance prediction model."""

    dataframe = prepare_training_data()

    features = [
        "total_classes",
        "attendance_percentage",
        "recent_attendance_percentage",
        "absent_streak",
        "day_of_week"
    ]

    X = dataframe[features]
    y = dataframe["target"]

    if len(dataframe) < 30:
        raise ValueError(
            "At least 30 training samples are required."
        )

    if y.nunique() < 2:
        raise ValueError(
            "Training data must contain both present and absent outcomes."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=8,
        random_state=42,
        class_weight="balanced"
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    return {
        "model": model,
        "accuracy": round(accuracy * 100, 2),
        "training_samples": len(X_train),
        "testing_samples": len(X_test),
        "features": features
          }
