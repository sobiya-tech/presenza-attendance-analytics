import os
from datetime import datetime

from flask import Blueprint, request, jsonify, send_file

from services.report_service import (
    export_attendance_csv,
    export_attendance_excel,
    export_attendance_pdf
)


# ==========================================
# PRESENZA - REPORT API
# ==========================================

reports_bp = Blueprint(
    "reports",
    __name__,
    url_prefix="/api/reports"
)


@reports_bp.route("/<string:report_format>", methods=["GET"])
def download_report(report_format):
    """Generate and download attendance reports."""

    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    try:
        for date_value in (start_date, end_date):
            if date_value:
                datetime.strptime(date_value, "%Y-%m-%d")

        if start_date and end_date and start_date > end_date:
            raise ValueError("Start date cannot be after end date.")

        exporters = {
            "csv": export_attendance_csv,
            "excel": export_attendance_excel,
            "pdf": export_attendance_pdf
        }

        if report_format not in exporters:
            return jsonify({
                "success": False,
                "error": "Supported formats: CSV, Excel and PDF."
            }), 400

        filepath = exporters[report_format](
            start_date,
            end_date
        )

        return send_file(
            filepath,
            as_attachment=True,
            download_name=os.path.basename(filepath)
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400
