#!/usr/bin/env python3
"""Comprehensive verification script for DataHub Specs MVP setup."""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check Python version."""
    print("📌 Python Version")
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    min_version = (3, 9)
    current_version = (sys.version_info.major, sys.version_info.minor)

    if current_version >= min_version:
        print(f"  ✅ Python {version} (required: {min_version[0]}.{min_version[1]}+)")
        return True
    else:
        print(f"  ❌ Python {version} (required: {min_version[0]}.{min_version[1]}+)")
        return False


def check_file_structure():
    """Check that all required files exist."""
    print("\n📁 File Structure")

    root = Path(__file__).parent
    required_files = [
        "src/__init__.py",
        "src/config.py",
        "src/database.py",
        "src/rule_registry.py",
        "src/schema_registry.py",
        "src/server.py",
        "src/engine.py",
        "src/validation_engine.py",
        "src/validators/__init__.py",
        "src/validators/phase1.py",
        "src/validators/phase2.py",
        "src/validators/phase3.py",
        "src/validators/phase4.py",
        "src/validators/phase5.py",
        "src/validators/phase6.py",
        "src/validators/phase7.py",
        "frontend/package.json",
        "frontend/src/App.jsx",
        "frontend/src/api.js",
        "frontend/src/components/UploadZone.jsx",
        "frontend/src/components/ValidationResults.jsx",
        "frontend/src/components/ResultsDetail.jsx",
        "frontend/src/components/SchemaTagging.jsx",
        "pyproject.toml",
        "sample_data.csv",
        "README.md",
    ]

    all_exist = True
    for file_path in required_files:
        full_path = root / file_path
        if full_path.exists():
            size = full_path.stat().st_size
            if size < 1024:
                size_str = f"{size}B"
            elif size < 1024 * 1024:
                size_str = f"{size // 1024}KB"
            else:
                size_str = f"{size // (1024 * 1024)}MB"
            print(f"  ✅ {file_path} ({size_str})")
        else:
            print(f"  ❌ {file_path} MISSING")
            all_exist = False

    return all_exist


def check_dependencies():
    """Check required Python packages."""
    print("\n📦 Dependencies")

    required_packages = [
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "pandas",
        "psycopg2",
    ]

    all_installed = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} NOT INSTALLED")
            all_installed = False

    return all_installed


def check_validator_imports():
    """Check that validators can be imported."""
    print("\n🔍 Validator Imports")

    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from src import validators
        from src.rule_registry import get_registry

        registry = get_registry()
        total_rules = len(registry.get_all_rules())

        print(f"  ✅ Validators module imported successfully")
        print(f"  ✅ Registry initialized with {total_rules} validators")

        # Check each phase
        for phase in range(1, 8):
            phase_rules = registry.get_rules_by_phase(phase)
            print(f"     Phase {phase}: {len(phase_rules)} validators")

        return total_rules == 48  # MVP target

    except Exception as e:
        print(f"  ❌ Error importing validators: {str(e)}")
        return False


def check_sample_data():
    """Check sample data file."""
    print("\n📄 Sample Data")

    sample_file = Path(__file__).parent / "sample_data.csv"

    if sample_file.exists():
        with open(sample_file, "r") as f:
            lines = len(f.readlines())
        print(f"  ✅ sample_data.csv exists ({lines} lines)")
        return True
    else:
        print(f"  ❌ sample_data.csv NOT FOUND")
        return False


def check_database_config():
    """Check database configuration."""
    print("\n🗄️  Database Configuration")

    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from src.config import DATABASE_URL

        # Mask password for security
        safe_url = DATABASE_URL.replace("postgres:", "***:")
        print(f"  ✅ DATABASE_URL configured: {safe_url}")

        if "localhost" in DATABASE_URL or "127.0.0.1" in DATABASE_URL:
            print(f"  📝 Using local database (development mode)")

        return True

    except Exception as e:
        print(f"  ❌ Database config error: {str(e)}")
        return False


def main():
    """Run all verification checks."""
    print("=" * 70)
    print("DataHub Specs MVP - Setup Verification")
    print("=" * 70)

    checks = [
        ("Python Version", check_python_version),
        ("File Structure", check_file_structure),
        ("Dependencies", check_dependencies),
        ("Validator Imports", check_validator_imports),
        ("Sample Data", check_sample_data),
        ("Database Configuration", check_database_config),
    ]

    results = []
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"\n❌ FATAL ERROR in {check_name}: {str(e)}")
            results.append((check_name, False))

    # Summary
    print("\n" + "=" * 70)
    print("Verification Summary")
    print("=" * 70)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for check_name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")

    print(f"\n{passed}/{total} checks passed")

    if passed == total:
        print("\n🎉 Setup verification PASSED - Ready to start!")
        print("\nNext steps:")
        print("  1. Start backend:  python -m src.server")
        print("  2. Start frontend: cd frontend && npm run dev")
        print("  3. Test:          curl http://localhost:5000/health")
        return 0
    else:
        print(f"\n⚠️  Setup verification FAILED - {total - passed} issues found")
        print("\nPlease fix the issues above and run this script again.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
