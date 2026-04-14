"""Configuration and constants."""

import os
from typing import Optional

# Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./datahub.db"
)

# Server
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
# Railway uses PORT env var, check that first
SERVER_PORT = int(os.getenv("PORT", os.getenv("SERVER_PORT", "5000")))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# Large file handling (production-ready)
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 5 * 1024 * 1024 * 1024))  # 5GB default
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 600))  # 10 minutes for large validations
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 50000))  # Rows to process at a time for streaming

# Validation Phases
PHASES = {
    1: {"name": "Bestandscontrole", "description": "File control"},
    2: {"name": "Structuurherkenning", "description": "Structure recognition"},
    3: {"name": "Beschrijvende statistieken", "description": "Descriptive statistics"},
    4: {"name": "Inhoudsvalidatie", "description": "Content validation"},
    5: {"name": "Consistentiecontroles", "description": "Consistency checks"},
    6: {"name": "Kruiscontrole", "description": "Cross-checks"},
    7: {"name": "Aanbevelingen", "description": "Recommendations"},
}

# Check categories
CHECK_CATEGORIES = {
    "file": "File-level checks",
    "structure": "Structure checks",
    "content": "Content checks",
    "consistency": "Consistency checks",
    "cross": "Cross-checks",
    "recommendation": "Recommendations",
}

# Severity levels
SEVERITY_LEVELS = ["info", "warning", "error", "critical"]

# Default validation result status
VALIDATION_STATUS_CHOICES = ["pending", "valid", "invalid", "warnings"]
