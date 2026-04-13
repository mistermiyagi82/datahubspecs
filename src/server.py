"""FastAPI server with validation endpoints."""

import hashlib
import json
from typing import Optional

from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uvicorn

from .config import SERVER_HOST, SERVER_PORT, DEBUG, MAX_FILE_SIZE, REQUEST_TIMEOUT
from .database import init_db, get_db, SessionLocal
from .engine import ValidationEngine
from .schema_registry import SchemaRegistry
# Import validators to trigger auto-registration
from . import validators_example  # noqa: F401


# Initialize FastAPI app
app = FastAPI(
    title="DataHub Specs",
    description="Data validation and schema registry API",
    version="0.1.0",
)

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    try:
        init_db(echo=DEBUG)
        print("Database initialized successfully")
    except Exception as e:
        print(f"Failed to initialize database: {e}")
        raise


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "datahub-specs",
        "version": "0.1.0",
    }


# Validation endpoints
@app.post("/validate")
async def validate_file(
    file: UploadFile = File(...),
    schema_name: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    """
    Validate a CSV file through all 7 phases.

    Supports files up to MAX_FILE_SIZE (default 5GB).
    Validations may take several minutes for large files.

    Returns:
        Comprehensive validation report with mock results
    """
    try:
        content = await file.read()

        # Check file size
        if len(content) > MAX_FILE_SIZE:
            return JSONResponse(
                content={
                    "error": f"File exceeds maximum size of {MAX_FILE_SIZE / (1024**3):.1f}GB",
                    "status": "error",
                },
                status_code=413,
            )

        engine = ValidationEngine(db)
        report = engine.validate_file(
            file_content=content,
            file_name=file.filename,
            schema_name=schema_name,
        )

        return JSONResponse(content=report, status_code=200)

    except Exception as e:
        return JSONResponse(
            content={
                "error": str(e),
                "status": "error",
            },
            status_code=500,
        )


@app.get("/validate/{file_hash}")
async def get_validation_result(file_hash: str, db: Session = Depends(get_db)):
    """Retrieve a previous validation result."""
    engine = ValidationEngine(db)
    result = engine.get_result(file_hash)

    if not result:
        raise HTTPException(status_code=404, detail="Validation result not found")

    return JSONResponse(content=result, status_code=200)


# Schema endpoints
@app.post("/schema/tag")
async def tag_file_with_schema(
    file_hash: str = Form(...),
    schema_name: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Associate a validated file with a schema.

    Args:
        file_hash: SHA256 hash of the file
        schema_name: Name of the schema to associate
    """
    try:
        registry = SchemaRegistry(db)
        tag = registry.tag_file_with_schema(
            file_hash=file_hash,
            schema_name=schema_name,
        )

        return JSONResponse(
            content={
                "file_hash": tag.file_hash,
                "schema_id": tag.schema_id,
                "tagged_at": tag.tagged_at.isoformat(),
            },
            status_code=201,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        return JSONResponse(
            content={"error": str(e)},
            status_code=500,
        )


@app.post("/schema")
async def create_schema(
    name: str = Form(...),
    description: Optional[str] = Form(None),
    columns_json: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Create a new schema.

    Args:
        name: Unique schema name
        description: Optional description
        columns_json: JSON string of column definitions
    """
    try:
        columns = json.loads(columns_json)
        registry = SchemaRegistry(db)
        schema = registry.create_schema(
            name=name,
            columns=columns,
            description=description,
        )

        return JSONResponse(
            content={
                "id": schema.id,
                "name": schema.name,
                "description": schema.description,
                "columns": columns,
                "created_at": schema.created_at.isoformat(),
            },
            status_code=201,
        )

    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid columns_json")
    except Exception as e:
        return JSONResponse(
            content={"error": str(e)},
            status_code=500,
        )


@app.get("/schema/{schema_name}")
async def get_schema(schema_name: str, db: Session = Depends(get_db)):
    """Get schema info and upload history."""
    registry = SchemaRegistry(db)
    info = registry.get_schema_info(schema_name)

    if not info:
        raise HTTPException(status_code=404, detail="Schema not found")

    return JSONResponse(content=info, status_code=200)


@app.get("/schemas")
async def list_schemas(db: Session = Depends(get_db)):
    """List all registered schemas."""
    registry = SchemaRegistry(db)
    schemas = registry.list_schemas()

    return JSONResponse(
        content=[
            {
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "created_at": s.created_at.isoformat(),
            }
            for s in schemas
        ],
        status_code=200,
    )


@app.get("/schema/{schema_name}/compare/{other_schema_name}")
async def compare_schemas(
    schema_name: str,
    other_schema_name: str,
    db: Session = Depends(get_db),
):
    """Compare two schemas."""
    registry = SchemaRegistry(db)
    comparison = registry.compare_schemas(schema_name, other_schema_name)

    return JSONResponse(content=comparison, status_code=200)


@app.get("/rules")
async def list_rules(phase: Optional[int] = None):
    """List all registered validation rules."""
    from .rule_registry import get_registry
    registry = get_registry()
    rules = registry.list_rules(phase=phase)

    return JSONResponse(
        content={
            "total_rules": len(rules),
            "rules": rules,
        },
        status_code=200,
    )


if __name__ == "__main__":
    uvicorn.run(
        "src.server:app",
        host=SERVER_HOST,
        port=SERVER_PORT,
        reload=DEBUG,
        timeout_keep_alive=REQUEST_TIMEOUT,
    )
