"""Database initialization and session management."""

import json
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, DateTime, Text, Boolean, Float, ForeignKey, create_engine
)
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.pool import NullPool, StaticPool

from .config import DATABASE_URL

# Create base class for models
Base = declarative_base()

# Define models
class Schema(Base):
    """Registered data schema."""
    __tablename__ = "schemas"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    columns_json = Column(Text, nullable=False)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Schema(id={self.id}, name={self.name})>"


class ValidationResult(Base):
    """Stores validation results for uploaded files."""
    __tablename__ = "validation_results"

    id = Column(Integer, primary_key=True)
    file_hash = Column(String(64), unique=True, nullable=False, index=True)
    schema_id = Column(Integer, ForeignKey("schemas.id"), nullable=True)
    file_name = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False)  # valid, invalid, warnings, pending
    report_json = Column(Text, nullable=False)  # Full validation report as JSON
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<ValidationResult(id={self.id}, file_hash={self.file_hash}, status={self.status})>"


class SchemaTag(Base):
    """Links validated files to schemas."""
    __tablename__ = "schema_tags"

    id = Column(Integer, primary_key=True)
    file_hash = Column(String(64), ForeignKey("validation_results.file_hash"), nullable=False)
    schema_id = Column(Integer, ForeignKey("schemas.id"), nullable=False)
    tagged_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<SchemaTag(file_hash={self.file_hash}, schema_id={self.schema_id})>"


class RuleExecution(Base):
    """Tracks which rules executed during validation."""
    __tablename__ = "rule_executions"

    id = Column(Integer, primary_key=True)
    validation_result_id = Column(Integer, ForeignKey("validation_results.id"), nullable=False)
    check_id = Column(String(50), nullable=False)
    rule_name = Column(String(255), nullable=False)
    phase = Column(Integer, nullable=False)
    status = Column(String(50), nullable=False)  # passed, failed, skipped
    details_json = Column(Text, nullable=True)
    executed_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<RuleExecution(check_id={self.check_id}, status={self.status})>"


# Session factory
engine = None
SessionLocal = None


def init_db(database_url: str = DATABASE_URL, echo: bool = False):
    """Initialize database and create tables."""
    global engine, SessionLocal

    # Use StaticPool for SQLite (needed for test/dev), NullPool for others
    poolclass = StaticPool if "sqlite" in database_url else NullPool

    engine = create_engine(
        database_url,
        echo=echo,
        poolclass=poolclass,
        connect_args={"check_same_thread": False} if "sqlite" in database_url else {},
    )

    SessionLocal = sessionmaker(bind=engine, class_=Session)

    # Create all tables
    Base.metadata.create_all(bind=engine)
    print(f"Database initialized: {database_url}")
    return engine


def get_db():
    """Get a database session."""
    if SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
