import os
import csv
import io

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet

from database.db import get_connection
from config import UPLOAD_DIR


# ==========================================
# PRESENZA - REPORT GENERATION
# ==========================================

def get_attendance_report(start_date=None, end_date=None):
    """Retrieve attendance records for report generation."""

    connection = get_connection()

    try:
        query = """
            SELECT
                s.register_number,
                s.full_name,
                s.department,
                sub.subject_code,
                sub.subject_name,
                a.attendance_date,
                a.status
            FROM attendance a
            JOIN students s
                ON a.student_id = s.id
            JOIN subjects sub
                ON a.subject_id = sub.id
            WHERE 1 = 1
        """

        parameters = []

        if start_date:
            query += " AND a.attendance_date >= ?"
            parameters.append(start_date)

        if end_date:
            query += " AND a.attendance_date <= ?"
            parameters.append(end_date)

        query += " ORDER BY a.attendance_date DESC, s.full_name"

        cursor = connection.cursor()
        cursor.execute(query, parameters)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def export_attendance_csv(start_date=None, end_date=None):
    """Export attendance records as CSV."""

    records = get_attendance_report(start_date, end_date)

    filename = "attendance_report.csv"
    filepath = os.path.join(UPLOAD_DIR, filename)

    fieldnames = [
        "register_number",
        "full_name",
        "department",
        "subject_code",
        "subject_name",
        "attendance_date",
        "status"
    ]

    with open(filepath, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(records)

    return filepath


def export_attendance_excel(start_date=None, end_date=None):
    """Export attendance records as Excel."""

    records = get_attendance_report(start_date, end_date)

    filename = "attendance_report.xlsx"
    filepath = os.path.join(UPLOAD_DIR, filename)

    columns = [
        "register_number",
        "full_name",
        "department",
        "subject_code",
        "subject_name",
        "attendance_date",
        "status"
    ]

    dataframe = pd.DataFrame(
        records,
        columns=columns
    )

    dataframe.to_excel(
        filepath,
        index=False,
        sheet_name="Attendance"
    )

    return filepath


def export_attendance_pdf(start_date=None, end_date=None):
    """Generate a PDF attendance report."""

    records = get_attendance_report(start_date, end_date)

    filename = "attendance_report.pdf"
    filepath = os.path.join(UPLOAD_DIR, filename)

    document = SimpleDocTemplate(
        filepath,
        pagesize=landscape(A4)
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph(
            "PRESENZA - Attendance Report",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 20))

    table_data = [[
        "Register No.",
        "Student Name",
        "Department",
        "Subject Code",
        "Subject",
        "Date",
        "Status"
    ]]

    for record in records:
        table_data.append([
            record["register_number"],
            record["full_name"],
            record["department"],
            record["subject_code"],
            record["subject_name"],
            str(record["attendance_date"]),
            record["status"]
        ])

    report_table = Table(
        table_data,
        repeatRows=1
    )

    report_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172554")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F5F9")
        ]),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(report_table)

    document.build(elements)

    return filepath
