"""Schema Registry for storing and comparing data schemas."""

import json
import hashlib
from datetime import datetime
from typing import Optional, Dict, List, Any
from sqlalchemy.orm import Session

from .database import Schema, SchemaTag, ValidationResult


class SchemaRegistry:
    """Manages data schemas and their associated metadata."""

    def __init__(self, db: Session):
        """
        Initialize schema registry with a database session.

        Args:
            db: SQLAlchemy session
        """
        self.db = db

    def create_schema(
        self,
        name: str,
        columns: List[Dict[str, Any]],
        description: Optional[str] = None,
    ) -> Schema:
        """
        Create and store a new schema.

        Args:
            name: Unique schema name
            columns: List of column definitions [{"name": str, "type": str, ...}, ...]
            description: Optional description

        Returns:
            Schema object
        """
        columns_json = json.dumps(columns)

        schema = Schema(
            name=name,
            description=description,
            columns_json=columns_json,
            created_at=datetime.utcnow(),
        )

        self.db.add(schema)
        self.db.commit()
        self.db.refresh(schema)
        return schema

    def get_schema(self, name: str) -> Optional[Schema]:
        """Get a schema by name."""
        return self.db.query(Schema).filter(Schema.name == name).first()

    def get_schema_by_id(self, schema_id: int) -> Optional[Schema]:
        """Get a schema by ID."""
        return self.db.query(Schema).filter(Schema.id == schema_id).first()

    def list_schemas(self) -> List[Schema]:
        """List all registered schemas."""
        return self.db.query(Schema).all()

    def get_schema_columns(self, schema_name: str) -> Optional[List[Dict]]:
        """
        Get columns for a schema.

        Returns:
            List of column dicts or None if schema not found
        """
        schema = self.get_schema(schema_name)
        if not schema:
            return None
        return json.loads(schema.columns_json)

    def compare_schemas(self, schema1_name: str, schema2_name: str) -> Dict[str, Any]:
        """
        Compare two schemas and return differences.

        Returns:
            {
                "same": bool,
                "schema1_columns": [...],
                "schema2_columns": [...],
                "missing_in_schema2": [...],
                "missing_in_schema1": [...],
                "different": [...]
            }
        """
        schema1 = self.get_schema(schema1_name)
        schema2 = self.get_schema(schema2_name)

        if not schema1 or not schema2:
            return {
                "same": False,
                "error": "One or both schemas not found",
                "schema1_columns": None,
                "schema2_columns": None,
            }

        cols1 = json.loads(schema1.columns_json)
        cols2 = json.loads(schema2.columns_json)

        col1_names = {c.get("name") for c in cols1}
        col2_names = {c.get("name") for c in cols2}

        missing_in_2 = col1_names - col2_names
        missing_in_1 = col2_names - col1_names

        return {
            "same": col1_names == col2_names,
            "schema1_columns": cols1,
            "schema2_columns": cols2,
            "missing_in_schema2": list(missing_in_2),
            "missing_in_schema1": list(missing_in_1),
            "schema1_count": len(cols1),
            "schema2_count": len(cols2),
        }

    def tag_file_with_schema(
        self,
        file_hash: str,
        schema_name: str,
        validation_result_id: Optional[int] = None,
    ) -> SchemaTag:
        """
        Associate a validated file with a schema.

        Args:
            file_hash: Hash of the file
            schema_name: Name of the schema
            validation_result_id: Optional ID of the validation result

        Returns:
            SchemaTag object
        """
        schema = self.get_schema(schema_name)
        if not schema:
            raise ValueError(f"Schema '{schema_name}' not found")

        tag = SchemaTag(
            file_hash=file_hash,
            schema_id=schema.id,
            tagged_at=datetime.utcnow(),
        )

        self.db.add(tag)
        self.db.commit()
        self.db.refresh(tag)
        return tag

    def get_schema_upload_history(self, schema_name: str) -> List[Dict[str, Any]]:
        """
        Get all files tagged with a schema.

        Returns:
            List of {file_hash, tagged_at, validation_result} dicts
        """
        schema = self.get_schema(schema_name)
        if not schema:
            return []

        tags = self.db.query(SchemaTag).filter(SchemaTag.schema_id == schema.id).all()

        history = []
        for tag in tags:
            val_result = (
                self.db.query(ValidationResult)
                .filter(ValidationResult.file_hash == tag.file_hash)
                .first()
            )
            history.append({
                "file_hash": tag.file_hash,
                "file_name": val_result.file_name if val_result else "unknown",
                "tagged_at": tag.tagged_at.isoformat(),
                "status": val_result.status if val_result else "unknown",
            })

        return history

    def get_schema_info(self, schema_name: str) -> Optional[Dict[str, Any]]:
        """
        Get complete info about a schema including upload history.

        Returns:
            {
                "id": int,
                "name": str,
                "description": str,
                "columns": [...]
                "created_at": str,
                "upload_history": [...]
            }
        """
        schema = self.get_schema(schema_name)
        if not schema:
            return None

        history = self.get_schema_upload_history(schema_name)

        return {
            "id": schema.id,
            "name": schema.name,
            "description": schema.description,
            "columns": json.loads(schema.columns_json),
            "created_at": schema.created_at.isoformat(),
            "upload_history": history,
        }
