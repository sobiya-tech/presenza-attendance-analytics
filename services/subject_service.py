import sqlite3

from database.db import get_connection


# ==========================================
# PRESENZA - SUBJECT MANAGEMENT
# ==========================================

def create_subject(subject_code, subject_name, faculty_id=None):
    """Create a new subject."""

    if not subject_code or not subject_name:
        raise ValueError(
            "Subject code and name are required."
        )

    subject_code = str(subject_code).strip().upper()
    subject_name = str(subject_name).strip()

    if not subject_code or not subject_name:
        raise ValueError(
            "Subject code and name cannot be empty."
        )

    if faculty_id is not None:
        try:
            faculty_id = int(faculty_id)

            if faculty_id <= 0:
                raise ValueError()

        except (TypeError, ValueError) as error:
            raise ValueError("Invalid faculty ID.") from error

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO subjects (
                subject_code,
                subject_name,
                faculty_id
            )
            VALUES (?, ?, ?)
        """, (
            subject_code,
            subject_name,
            faculty_id
        ))

        connection.commit()

        return cursor.lastrowid

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Subject code already exists or faculty is invalid."
        ) from error

    finally:
        connection.close()


def get_all_subjects():
    """Retrieve all subjects with faculty details."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                sub.id,
                sub.subject_code,
                sub.subject_name,
                sub.faculty_id,
                f.faculty_name
            FROM subjects sub
            LEFT JOIN faculty f
                ON sub.faculty_id = f.id
            ORDER BY sub.subject_name ASC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_subject_by_id(subject_id):
    """Retrieve a subject using its ID."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM subjects
            WHERE id = ?
        """, (subject_id,))

        subject = cursor.fetchone()

        return dict(subject) if subject else None

    finally:
        connection.close()


def search_subjects(keyword):
    """Search subjects by code or name."""

    keyword = str(keyword or "").strip()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM subjects
            WHERE subject_code LIKE ?
               OR subject_name LIKE ?
            ORDER BY subject_name ASC
        """, (
            f"%{keyword}%",
            f"%{keyword}%"
        ))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def update_subject(subject_id, **updates):
    """Update subject information."""

    allowed_fields = {
        "subject_code",
        "subject_name",
        "faculty_id"
    }

    if not updates:
        raise ValueError("No update information provided.")

    if not set(updates).issubset(allowed_fields):
        raise ValueError("Invalid subject fields.")

    for field in ("subject_code", "subject_name"):
        if field in updates:

            if updates[field] is None:
                raise ValueError(
                    f"{field} cannot be empty."
                )

            updates[field] = str(updates[field]).strip()

            if not updates[field]:
                raise ValueError(
                    f"{field} cannot be empty."
                )

    if "subject_code" in updates:
        updates["subject_code"] = updates["subject_code"].upper()

    if "faculty_id" in updates and updates["faculty_id"] is not None:
        try:
            updates["faculty_id"] = int(updates["faculty_id"])

            if updates["faculty_id"] <= 0:
                raise ValueError()

        except (TypeError, ValueError) as error:
            raise ValueError("Invalid faculty ID.") from error

    columns = ", ".join(
        f"{field} = ?" for field in updates
    )

    values = list(updates.values())
    values.append(subject_id)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            f"UPDATE subjects SET {columns} WHERE id = ?",
            values
        )

        connection.commit()

        return cursor.rowcount > 0

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Subject code already exists or faculty is invalid."
        ) from error

    finally:
        connection.close()


def delete_subject(subject_id):
    """Delete a subject and its attendance records."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM subjects
            WHERE id = ?
        """, (subject_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
