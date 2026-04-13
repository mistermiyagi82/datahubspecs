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
SERVER_PORT = int(os.getenv("SERVER_PORT", "5000"))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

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
