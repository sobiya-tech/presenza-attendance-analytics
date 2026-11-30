import sqlite3

from database.db import get_connection


# ==========================================
# PRESENZA - FACULTY MANAGEMENT
# ==========================================

def create_faculty(faculty_name, email, department):
    """Register a new faculty member."""

    if not faculty_name or not email or not department:
        raise ValueError("All faculty details are required.")

    faculty_name = str(faculty_name).strip()
    email = str(email).strip().lower()
    department = str(department).strip()

    if not faculty_name or not email or not department:
        raise ValueError("Faculty details cannot be empty.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO faculty (
                faculty_name,
                email,
                department
            )
            VALUES (?, ?, ?)
        """, (
            faculty_name,
            email,
            department
        ))

        connection.commit()

        return cursor.lastrowid

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Faculty email already exists."
        ) from error

    finally:
        connection.close()


def get_all_faculty():
    """Retrieve all faculty members."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM faculty
            ORDER BY faculty_name ASC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_faculty_by_id(faculty_id):
    """Retrieve faculty using their ID."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM faculty
            WHERE id = ?
        """, (faculty_id,))

        faculty = cursor.fetchone()

        return dict(faculty) if faculty else None

    finally:
        connection.close()


def search_faculty(keyword):
    """Search faculty by name, email or department."""

    keyword = str(keyword or "").strip()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM faculty
            WHERE faculty_name LIKE ?
               OR email LIKE ?
               OR department LIKE ?
            ORDER BY faculty_name ASC
        """, (
            f"%{keyword}%",
            f"%{keyword}%",
            f"%{keyword}%"
        ))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def update_faculty(faculty_id, **updates):
    """Update existing faculty information."""

    allowed_fields = {
        "faculty_name",
        "email",
        "department"
    }

    if not updates:
        raise ValueError("No update information provided.")

    if not set(updates).issubset(allowed_fields):
        raise ValueError("Invalid faculty fields.")

    for field in allowed_fields:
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

    if "email" in updates:
        updates["email"] = updates["email"].lower()

    columns = ", ".join(
        f"{field} = ?" for field in updates
    )

    values = list(updates.values())
    values.append(faculty_id)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            f"UPDATE faculty SET {columns} WHERE id = ?",
            values
        )

        connection.commit()

        return cursor.rowcount > 0

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Faculty email already exists."
        ) from error

    finally:
        connection.close()


def delete_faculty(faculty_id):
    """Delete faculty and unlink assigned subjects."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM faculty
            WHERE id = ?
        """, (faculty_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
