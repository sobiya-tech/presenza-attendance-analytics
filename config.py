import os

# ==========================================
# PRESENZA - APPLICATION CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Application Settings
PROJECT_NAME = "PRESENZA"
PROJECT_VERSION = "1.0.0"
DEBUG = False

# Database Configuration
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DATABASE_PATH = os.path.join(DATABASE_DIR, "presenza.db")

# Upload Configuration
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
MAX_UPLOAD_SIZE = 16 * 1024 * 1024

ALLOWED_EXTENSIONS = {"csv", "xlsx"}

# Machine Learning Configuration
RANDOM_STATE = 42
TEST_SIZE = 0.20

# Attendance Rules
MINIMUM_ATTENDANCE = 75

# Security
SECRET_KEY = os.environ.get("SECRET_KEY")

if not SECRET_KEY:
    SECRET_KEY = "development-only-change-before-deployment"

# Create required directories
os.makedirs(DATABASE_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)
