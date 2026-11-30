import sqlite3
from datetime import datetime

from database.db import get_connection


# ==========================================
# PRESENZA - ATTENDANCE MANAGEMENT
# ==========================================

VALID_STATUSES = {"Present", "Absent", "Late"}


def validate_positive_id(value, field_name):
    """Validate student or subject ID."""

    try:
        value = int(value)

        if value <= 0:
            raise ValueError()

        return value

    except (TypeError, ValueError) as error:
        raise ValueError(
            f"Invalid {field_name}."
        ) from error


def validate_attendance_date(attendance_date):
    """Validate attendance date format."""

    if not isinstance(attendance_date, str):
        raise ValueError(
            "Date must follow YYYY-MM-DD format."
        )

    try:
        datetime.strptime(attendance_date, "%Y-%m-%d")

    except ValueError as error:
        raise ValueError(
            "Date must follow YYYY-MM-DD format."
        ) from error

    if datetime.strptime(
        attendance_date, "%Y-%m-%d"
    ).strftime("%Y-%m-%d") != attendance_date:
        raise ValueError(
            "Invalid attendance date."
        )


def mark_attendance(student_id, subject_id, attendance_date, status):
    """Record attendance for a student and subject."""

    student_id = validate_positive_id(
        student_id, "student ID"
    )

    subject_id = validate_positive_id(
        subject_id, "subject ID"
    )

    validate_attendance_date(attendance_date)

    if not isinstance(status, str) or status not in VALID_STATUSES:
        raise ValueError("Invalid attendance status.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO attendance (
                student_id,
                subject_id,
                attendance_date,
                status
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT (
                student_id,
                subject_id,
                attendance_date
            )
            DO UPDATE SET
                status = excluded.status
        """, (
            student_id,
            subject_id,
            attendance_date,
            status
        ))

        connection.commit()

        return True

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Student or subject does not exist."
        ) from error

    finally:
        connection.close()


def get_attendance_by_date(attendance_date, subject_id=None):
    """Retrieve attendance records for a particular date."""

    validate_attendance_date(attendance_date)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if subject_id is None:
            cursor.execute("""
                SELECT
                    a.id,
                    a.student_id,
                    s.register_number,
                    s.full_name,
                    a.subject_id,
                    sub.subject_name,
                    a.attendance_date,
                    a.status
                FROM attendance a
                JOIN students s
                    ON a.student_id = s.id
                JOIN subjects sub
                    ON a.subject_id = sub.id
                WHERE a.attendance_date = ?
                ORDER BY s.full_name
            """, (attendance_date,))

        else:
            subject_id = validate_positive_id(
                subject_id, "subject ID"
            )

            cursor.execute("""
                SELECT
                    a.id,
                    a.student_id,
                    s.register_number,
                    s.full_name,
                    a.subject_id,
                    sub.subject_name,
                    a.attendance_date,
                    a.status
                FROM attendance a
                JOIN students s
                    ON a.student_id = s.id
                JOIN subjects sub
                    ON a.subject_id = sub.id
                WHERE a.attendance_date = ?
                  AND a.subject_id = ?
                ORDER BY s.full_name
            """, (attendance_date, subject_id))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_student_attendance(student_id, subject_id=None):
    """Retrieve attendance history for a student."""

    student_id = validate_positive_id(
        student_id, "student ID"
    )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if subject_id is None:
            cursor.execute("""
                SELECT
                    a.id,
                    a.subject_id,
                    sub.subject_name,
                    a.attendance_date,
                    a.status
                FROM attendance a
                JOIN subjects sub
                    ON a.subject_id = sub.id
                WHERE a.student_id = ?
                ORDER BY a.attendance_date DESC
            """, (student_id,))

        else:
            subject_id = validate_positive_id(
                subject_id, "subject ID"
            )

            cursor.execute("""
                SELECT
                    a.id,
                    a.subject_id,
                    sub.subject_name,
                    a.attendance_date,
                    a.status
                FROM attendance a
                JOIN subjects sub
                    ON a.subject_id = sub.id
                WHERE a.student_id = ?
                  AND a.subject_id = ?
                ORDER BY a.attendance_date DESC
            """, (student_id, subject_id))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_subject_attendance(subject_id):
    """Retrieve all attendance records for a subject."""

    subject_id = validate_positive_id(
        subject_id, "subject ID"
    )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                a.id,
                s.register_number,
                s.full_name,
                a.attendance_date,
                a.status
            FROM attendance a
            JOIN students s
                ON a.student_id = s.id
            WHERE a.subject_id = ?
            ORDER BY a.attendance_date DESC
        """, (subject_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def delete_attendance(attendance_id):
    """Delete an attendance record."""

    attendance_id = validate_positive_id(
        attendance_id, "attendance ID"
    )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM attendance
            WHERE id = ?
        """, (attendance_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
