/* ==========================================
   PRESENZA - DASHBOARD APPLICATION
   Backend API Integration
========================================== */

"use strict";


// ==========================================
// API CONFIGURATION
// ==========================================

const API = {
    dashboard: "/api/analytics/dashboard",
    shortage: "/api/analytics/shortage"
};


// ==========================================
// DOM ELEMENTS
// ==========================================

const elements = {
    totalStudents: document.getElementById("totalStudents"),
    totalFaculty: document.getElementById("totalFaculty"),
    totalSubjects: document.getElementById("totalSubjects"),
    attendanceRate: document.getElementById("attendanceRate"),

    shortageTable: document.getElementById("shortageTable"),

    refreshButton: document.getElementById("refreshDashboard"),
    menuToggle: document.getElementById("menuToggle"),
    sidebar: document.getElementById("sidebar")
};


// ==========================================
// CHART REFERENCES
// ==========================================

let attendanceChart = null;
let distributionChart = null;


// ==========================================
// API REQUEST HANDLER
// ==========================================

async function fetchAPI(endpoint) {

    const response = await fetch(endpoint, {
        method: "GET",
        headers: {
            "Accept": "application/json"
        }
    });

    if (!response.ok) {
        throw new Error(
            `API request failed: ${response.status}`
        );
    }

    const data = await response.json();

    if (!data.success) {
        throw new Error(
            data.error || "Unable to retrieve data."
        );
    }

    return data;
}


// ==========================================
// NUMBER FORMATTING
// ==========================================

function formatNumber(value) {

    const number = Number(value);

    if (!Number.isFinite(number)) {
        return "0";
    }

    return number.toLocaleString("en-IN");
}


// ==========================================
// UPDATE DASHBOARD STATISTICS
// ==========================================

function updateStatistics(data) {

    elements.totalStudents.textContent =
        formatNumber(data.total_students);

    elements.totalFaculty.textContent =
        formatNumber(data.total_faculty);

    elements.totalSubjects.textContent =
        formatNumber(data.total_subjects);

    const percentage = Number(
        data.attendance_percentage || 0
    );

    elements.attendanceRate.textContent =
        `${percentage.toFixed(2)}%`;
}


// ==========================================
// ATTENDANCE BAR CHART
// ==========================================

function createAttendanceChart(data) {

    const canvas = document.getElementById(
        "attendanceChart"
    );

    if (!canvas || typeof Chart === "undefined") {
        return;
    }

    if (attendanceChart) {
        attendanceChart.destroy();
    }

    attendanceChart = new Chart(canvas, {

        type: "bar",

        data: {
            labels: [
                "Present",
                "Absent",
                "Late"
            ],

            datasets: [{
                label: "Attendance Records",

                data: [
                    Number(data.present || 0),
                    Number(data.absent || 0),
                    Number(data.late || 0)
                ],

                backgroundColor: [
                    "#10b981",
                    "#ef4444",
                    "#06b6d4"
                ],

                borderRadius: 7,
                borderSkipped: false,
                maxBarThickness: 65
            }]
        },

        options: {

            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                },

                tooltip: {
                    backgroundColor: "#0b1325",
                    titleColor: "#ffffff",
                    bodyColor: "#cbd5e1",
                    padding: 12
                }
            },

            scales: {

                x: {
                    grid: {
                        display: false
                    },

                    ticks: {
                        color: "#94a3b8"
                    },

                    border: {
                        display: false
                    }
                },

                y: {
                    beginAtZero: true,

                    ticks: {
                        precision: 0,
                        color: "#94a3b8"
                    },

                    grid: {
                        color: "rgba(148,163,184,0.10)"
                    },

                    border: {
                        display: false
                    }
                }

            }

        }

    });

}


// ==========================================
// ATTENDANCE DOUGHNUT CHART
// ==========================================

function createDistributionChart(data) {

    const canvas = document.getElementById(
        "distributionChart"
    );

    if (!canvas || typeof Chart === "undefined") {
        return;
    }

    if (distributionChart) {
        distributionChart.destroy();
    }

    distributionChart = new Chart(canvas, {

        type: "doughnut",

        data: {

            labels: [
                "Present",
                "Absent",
                "Late"
            ],

            datasets: [{

                data: [
                    Number(data.present || 0),
                    Number(data.absent || 0),
                    Number(data.late || 0)
                ],

                backgroundColor: [
                    "#10b981",
                    "#ef4444",
                    "#06b6d4"
                ],

                borderColor: "#111d33",
                borderWidth: 4,
                hoverOffset: 8
            }]

        },

        options: {

            responsive: true,
            maintainAspectRatio: false,

            cutout: "72%",

            plugins: {

                legend: {
                    position: "bottom",

                    labels: {
                        color: "#cbd5e1",
                        padding: 18,
                        usePointStyle: true,
                        pointStyle: "circle",
                        font: {
                            size: 11
                        }
                    }
                },

                tooltip: {
                    backgroundColor: "#0b1325",
                    padding: 12
                }

            }

        }

    });

}


// ==========================================
// ATTENDANCE SHORTAGE TABLE
// ==========================================

function createTableCell(value) {

    const cell = document.createElement("td");

    cell.textContent =
        value === null || value === undefined
            ? "-"
            : String(value);

    return cell;
}


function displayShortageStudents(students) {

    const table = elements.shortageTable;

    table.replaceChildren();

    if (!students || students.length === 0) {

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 5;
        cell.className = "empty-message";
        cell.textContent =
            "No attendance shortage records found.";

        row.appendChild(cell);
        table.appendChild(row);

        return;
    }

    students.forEach(student => {

        const row = document.createElement("tr");

        row.appendChild(
            createTableCell(student.register_number)
        );

        row.appendChild(
            createTableCell(student.full_name)
        );

        row.appendChild(
            createTableCell(student.subject_name)
        );

        const percentage = Number(
            student.attendance_percentage || 0
        );

        row.appendChild(
            createTableCell(`${percentage.toFixed(2)}%`)
        );

        const statusCell = document.createElement("td");

        const status = document.createElement("span");

        status.textContent = "Shortage";

        status.style.color = "#f87171";
        status.style.background = "rgba(239,68,68,0.12)";
        status.style.padding = "5px 9px";
        status.style.borderRadius = "6px";
        status.style.fontSize = "10px";

        statusCell.appendChild(status);
        row.appendChild(statusCell);

        table.appendChild(row);

    });

}


// ==========================================
// LOAD DASHBOARD DATA
// ==========================================

async function loadDashboard() {

    if (elements.refreshButton) {
        elements.refreshButton.disabled = true;
        elements.refreshButton.textContent = "Loading...";
    }

    try {

        const [dashboardData, shortageData] =
            await Promise.all([

                fetchAPI(API.dashboard),
                fetchAPI(API.shortage)

            ]);

        const summary = dashboardData.analytics;

        updateStatistics(summary);

        createAttendanceChart(summary);

        createDistributionChart(summary);

        displayShortageStudents(
            shortageData.shortage_students
        );

    }

    catch (error) {

        console.error(
            "PRESENZA Dashboard Error:",
            error
        );

        if (elements.shortageTable) {

            elements.shortageTable.innerHTML = `
                <tr>
                    <td colspan="5" class="empty-message">
                        Unable to load attendance data.
                        Please try again.
                    </td>
                </tr>
            `;

        }

    }

    finally {

        if (elements.refreshButton) {

            elements.refreshButton.disabled = false;

            elements.refreshButton.innerHTML =
                "<span>↻</span> Refresh Data";

        }

    }

}


// ==========================================
// REFRESH BUTTON
// ==========================================

if (elements.refreshButton) {

    elements.refreshButton.addEventListener(
        "click",
        loadDashboard
    );

}


// ==========================================
// MOBILE SIDEBAR
// ==========================================

if (elements.menuToggle && elements.sidebar) {

    elements.menuToggle.addEventListener(
        "click",
        () => {

            elements.sidebar.classList.toggle("open");

        }
    );

}


// ==========================================
// SIDEBAR NAVIGATION
// ==========================================

document.querySelectorAll(".menu-item").forEach(item => {

    item.addEventListener("click", event => {

        event.preventDefault();

        document.querySelectorAll(".menu-item").forEach(link => {

            link.classList.remove("active");

        });

        item.classList.add("active");

        if (elements.sidebar) {
            elements.sidebar.classList.remove("open");
        }

    });

});


// ==========================================
// INITIALIZE APPLICATION
// ==========================================

document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();

});
