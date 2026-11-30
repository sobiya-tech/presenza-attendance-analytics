import sqlite3
from datetime import datetime

from database.db import get_connection


# ==========================================
# PRESENZA - ATTENDANCE MANAGEMENT
# ==========================================

VALID_STATUSES = {"Present", "Absent", "Late"}


def mark_attendance(student_id, subject_id, attendance_date, status):
    """Record attendance for a student and subject."""

    if status not in VALID_STATUSES:
        raise ValueError("Invalid attendance status.")

    try:
        datetime.strptime(attendance_date, "%Y-%m-%d")
    except (TypeError, ValueError) as error:
        raise ValueError(
            "Date must follow YYYY-MM-DD format."
        ) from error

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
