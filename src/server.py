"""Flask API server for DataPraat validation."""

import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from pathlib import Path
import traceback

# Import our modules
from src.validation_engine import get_engine
from src.database import init_db, get_db, ValidationResult, Schema
from src.schema_registry import SchemaRegistry
from src import validators  # This imports all phases and registers them

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "ok", "message": "DataPraat validation engine running"})


@app.route('/validate', methods=['POST'])
def validate():
    """
    POST /validate - Accept a file and return validation report.
    
    Request:
        multipart/form-data with 'file' field
    
    Response:
        {
            "file_hash": str,
            "file_name": str,
            "status": "valid" | "invalid" | "warnings",
            "phases": {...},
            "summary": {...}
        }
    """
    try:
        # Check file was provided
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400

        # Read file content
        file_content = file.read()
        file_name = file.filename

        # Validate
        engine = get_engine()
        report = engine.validate_file(file_content, file_name)

        # Store in database
        from src.database import SessionLocal
        db = SessionLocal()
        try:
            val_result = ValidationResult(
                file_hash=report["file_hash"],
                file_name=file_name,
                status=report["status"],
                report_json=json.dumps(report),
            )
            db.add(val_result)
            db.commit()
        except Exception as e:
            db.rollback()
            # OK if it's a duplicate hash
            pass
        finally:
            db.close()

        return jsonify(report)

    except Exception as e:
        print(f"Error in /validate: {str(e)}")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/schema', methods=['POST'])
def create_schema():
    """
    POST /schema - Create a new schema.
    
    Request:
        {
            "name": str,
            "description": str (optional),
            "columns": [{"name": str, "type": str}, ...]
        }
    
    Response:
        {"id": int, "name": str, "created_at": str}
    """
    try:
        data = request.get_json()
        if not data or 'name' not in data or 'columns' not in data:
            return jsonify({"error": "Missing required fields: name, columns"}), 400

        from src.database import SessionLocal
        db = SessionLocal()
        try:
            registry = SchemaRegistry(db)
            schema = registry.create_schema(
                name=data['name'],
                columns=data['columns'],
                description=data.get('description', '')
            )
            db.commit()
            return jsonify({
                "id": schema.id,
                "name": schema.name,
                "created_at": schema.created_at.isoformat()
            }), 201
        finally:
            db.close()

    except Exception as e:
        print(f"Error in POST /schema: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/schema/<schema_name>', methods=['GET'])
def get_schema(schema_name):
    """
    GET /schema/<name> - Get schema details.
    
    Response:
        {
            "id": int,
            "name": str,
            "description": str,
            "columns": [...],
            "created_at": str,
            "upload_history": [...]
        }
    """
    try:
        from src.database import SessionLocal
        db = SessionLocal()
        try:
            registry = SchemaRegistry(db)
            info = registry.get_schema_info(schema_name)
            if not info:
                return jsonify({"error": "Schema not found"}), 404
            return jsonify(info)
        finally:
            db.close()

    except Exception as e:
        print(f"Error in GET /schema: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/schemas', methods=['GET'])
def list_schemas():
    """
    GET /schemas - List all schemas.
    
    Response:
        [{"name": str, "description": str, "created_at": str}, ...]
    """
    try:
        from src.database import SessionLocal
        db = SessionLocal()
        try:
            registry = SchemaRegistry(db)
            schemas = registry.list_schemas()
            return jsonify([{
                "name": s.name,
                "description": s.description,
                "created_at": s.created_at.isoformat()
            } for s in schemas])
        finally:
            db.close()

    except Exception as e:
        print(f"Error in GET /schemas: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/schema/tag', methods=['POST'])
def tag_schema():
    """
    POST /schema/tag - Tag a validation result with a schema.
    
    Request:
        {
            "file_hash": str,
            "schema_name": str,
            "description": str (optional)
        }
    
    Response:
        {"file_hash": str, "schema_name": str, "tagged_at": str}
    """
    try:
        data = request.get_json()
        if not data or 'file_hash' not in data or 'schema_name' not in data:
            return jsonify({"error": "Missing required fields"}), 400

        from src.database import SessionLocal
        db = SessionLocal()
        try:
            registry = SchemaRegistry(db)
            tag = registry.tag_file_with_schema(
                file_hash=data['file_hash'],
                schema_name=data['schema_name']
            )
            db.commit()
            return jsonify({
                "file_hash": tag.file_hash,
                "schema_name": data['schema_name'],
                "tagged_at": tag.tagged_at.isoformat()
            }), 201
        finally:
            db.close()

    except Exception as e:
        print(f"Error in POST /schema/tag: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/comparison/<schema1>/<schema2>', methods=['GET'])
def compare_schemas(schema1, schema2):
    """
    GET /comparison/<schema1>/<schema2> - Compare two schemas.
    
    Response:
        {
            "same": bool,
            "schema1_columns": [...],
            "schema2_columns": [...],
            "missing_in_schema2": [...],
            "missing_in_schema1": [...]
        }
    """
    try:
        from src.database import SessionLocal
        db = SessionLocal()
        try:
            registry = SchemaRegistry(db)
            comparison = registry.compare_schemas(schema1, schema2)
            return jsonify(comparison)
        finally:
            db.close()

    except Exception as e:
        print(f"Error in GET /comparison: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors."""
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    port = int(os.getenv('SERVER_PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
