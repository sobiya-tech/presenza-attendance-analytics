import sqlite3

from database.db import get_connection


# ==========================================
# PRESENZA - STUDENT MANAGEMENT
# ==========================================

def create_student(
    register_number,
    full_name,
    department,
    semester,
    email=None,
    section=None
):
    """Register a new student."""

    if not register_number or not full_name or not department:
        raise ValueError("Required student details are missing.")

    register_number = str(register_number).strip()
    full_name = str(full_name).strip()
    department = str(department).strip()

    email = str(email).strip().lower() if email else None
    section = str(section).strip() if section else None

    if not register_number or not full_name or not department:
        raise ValueError("Required student details cannot be empty.")

    try:
        semester = int(semester)

        if not 1 <= semester <= 12:
            raise ValueError()

    except (TypeError, ValueError) as error:
        raise ValueError("Invalid semester value.") from error

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO students (
                register_number,
                full_name,
                email,
                department,
                semester,
                section
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            register_number,
            full_name,
            email,
            department,
            semester,
            section
        ))

        connection.commit()

        return cursor.lastrowid

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Register number or email already exists."
        ) from error

    finally:
        connection.close()


def get_all_students():
    """Retrieve all registered students."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM students
            ORDER BY full_name ASC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_student_by_id(student_id):
    """Retrieve a student using their ID."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM students
            WHERE id = ?
        """, (student_id,))

        student = cursor.fetchone()

        return dict(student) if student else None

    finally:
        connection.close()


def search_students(keyword):
    """Search students by name or register number."""

    keyword = str(keyword or "").strip()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM students
            WHERE full_name LIKE ?
               OR register_number LIKE ?
            ORDER BY full_name ASC
        """, (
            f"%{keyword}%",
            f"%{keyword}%"
        ))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def update_student(student_id, **updates):
    """Update existing student information."""

    allowed_fields = {
        "register_number",
        "full_name",
        "email",
        "department",
        "semester",
        "section"
    }

    if not updates:
        raise ValueError("No update information provided.")

    if not set(updates).issubset(allowed_fields):
        raise ValueError("Invalid student fields.")

    for field in ("register_number", "full_name", "department"):
        if field in updates:
            if updates[field] is None:
                raise ValueError(f"{field} cannot be empty.")

            updates[field] = str(updates[field]).strip()

            if not updates[field]:
                raise ValueError(f"{field} cannot be empty.")

    if "email" in updates:
        updates["email"] = (
            str(updates["email"]).strip().lower()
            if updates["email"]
            else None
        )

    if "section" in updates:
        updates["section"] = (
            str(updates["section"]).strip()
            if updates["section"]
            else None
        )

    if "semester" in updates:
        try:
            updates["semester"] = int(updates["semester"])

            if not 1 <= updates["semester"] <= 12:
                raise ValueError()

        except (TypeError, ValueError) as error:
            raise ValueError("Invalid semester value.") from error

    columns = ", ".join(
        f"{field} = ?" for field in updates
    )

    values = list(updates.values())
    values.append(student_id)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            f"UPDATE students SET {columns} WHERE id = ?",
            values
        )

        connection.commit()

        return cursor.rowcount > 0

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Register number or email already exists."
        ) from error

    finally:
        connection.close()


def delete_student(student_id):
    """Delete a student and related attendance records."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM students
            WHERE id = ?
        """, (student_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
