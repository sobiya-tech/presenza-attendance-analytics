from database.db import get_connection

from config import MINIMUM_ATTENDANCE


# ==========================================
# PRESENZA - ACADEMIC ANALYTICS
# ==========================================

def calculate_percentage(attended, total):
    """Calculate attendance percentage."""

    if total == 0:
        return 0.0

    return round((attended / total) * 100, 2)


def get_dashboard_summary():
    """Get overall attendance dashboard statistics."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM faculty")
        total_faculty = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM subjects")
        total_subjects = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM attendance")
        total_records = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM attendance
            WHERE status = 'Present'
        """)
        present_records = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM attendance
            WHERE status = 'Absent'
        """)
        absent_records = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM attendance
            WHERE status = 'Late'
        """)
        late_records = cursor.fetchone()[0]

        attendance_percentage = calculate_percentage(
            present_records + late_records,
            total_records
        )

        return {
            "total_students": total_students,
            "total_faculty": total_faculty,
            "total_subjects": total_subjects,
            "total_records": total_records,
            "present": present_records,
            "absent": absent_records,
            "late": late_records,
            "attendance_percentage": attendance_percentage
        }

    finally:
        connection.close()


def get_student_attendance_analytics(student_id):
    """Calculate subject-wise attendance for a student."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                sub.id AS subject_id,
                sub.subject_code,
                sub.subject_name,

                COUNT(a.id) AS total_classes,

                SUM(
                    CASE
                        WHEN a.status IN ('Present', 'Late')
                        THEN 1
                        ELSE 0
                    END
                ) AS attended_classes,

                SUM(
                    CASE
                        WHEN a.status = 'Absent'
                        THEN 1
                        ELSE 0
                    END
                ) AS absent_classes

            FROM subjects sub

            LEFT JOIN attendance a
                ON sub.id = a.subject_id
                AND a.student_id = ?

            GROUP BY sub.id

            ORDER BY sub.subject_name
        """, (student_id,))

        results = []

        for row in cursor.fetchall():
            data = dict(row)

            total = data["total_classes"]
            attended = data["attended_classes"] or 0

            percentage = calculate_percentage(
                attended,
                total
            )

            data["attended_classes"] = attended
            data["absent_classes"] = data["absent_classes"] or 0
            data["attendance_percentage"] = percentage

            data["shortage"] = (
                total > 0 and percentage < MINIMUM_ATTENDANCE
            )

            results.append(data)

        return results

    finally:
        connection.close()


def get_subject_attendance_analytics(subject_id):
    """Calculate student-wise attendance for a subject."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                s.id AS student_id,
                s.register_number,
                s.full_name,

                COUNT(a.id) AS total_classes,

                SUM(
                    CASE
                        WHEN a.status IN ('Present', 'Late')
                        THEN 1
                        ELSE 0
                    END
                ) AS attended_classes,

                SUM(
                    CASE
                        WHEN a.status = 'Absent'
                        THEN 1
                        ELSE 0
                    END
                ) AS absent_classes

            FROM students s

            LEFT JOIN attendance a
                ON s.id = a.student_id
                AND a.subject_id = ?

            GROUP BY s.id

            ORDER BY s.full_name
        """, (subject_id,))

        results = []

        for row in cursor.fetchall():
            data = dict(row)

            total = data["total_classes"]
            attended = data["attended_classes"] or 0

            percentage = calculate_percentage(
                attended,
                total
            )

            data["attended_classes"] = attended
            data["absent_classes"] = data["absent_classes"] or 0
            data["attendance_percentage"] = percentage

            data["shortage"] = (
                total > 0 and percentage < MINIMUM_ATTENDANCE
            )

            results.append(data)

        return results

    finally:
        connection.close()


def get_attendance_shortage_students():
    """Find students below minimum attendance."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                s.id AS student_id,
                s.register_number,
                s.full_name,
                sub.subject_code,
                sub.subject_name,

                COUNT(a.id) AS total_classes,

                SUM(
                    CASE
                        WHEN a.status IN ('Present', 'Late')
                        THEN 1
                        ELSE 0
                    END
                ) AS attended_classes

            FROM students s

            CROSS JOIN subjects sub

            LEFT JOIN attendance a
                ON s.id = a.student_id
                AND sub.id = a.subject_id

            GROUP BY s.id, sub.id

            HAVING COUNT(a.id) > 0

            ORDER BY s.full_name
        """)

        shortage_students = []

        for row in cursor.fetchall():
            data = dict(row)

            total = data["total_classes"]
            attended = data["attended_classes"] or 0

            percentage = calculate_percentage(
                attended,
                total
            )

            if percentage < MINIMUM_ATTENDANCE:
                data["attended_classes"] = attended
                data["attendance_percentage"] = percentage
                data["minimum_required"] = MINIMUM_ATTENDANCE

                shortage_students.append(data)

        return shortage_students

    finally:
        connection.close()
