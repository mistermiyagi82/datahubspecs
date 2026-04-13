#!/usr/bin/env python3
"""Quick test script to verify backend validation engine works."""

import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

# Import validators first to trigger auto-registration
from src import validators  # noqa: F401
from src.validation_engine import ValidationEngine
from src.rule_registry import get_registry


def test_validator_registration():
    """Test that validators are registered."""
    registry = get_registry()

    print("🔍 Testing validator registration...")
    print(f"  Total validators registered: {len(registry.get_all_rules())}")

    for phase in range(1, 8):
        rules = registry.get_rules_by_phase(phase)
        print(f"  Phase {phase}: {len(rules)} validators")
        if len(rules) > 0:
            for rule in rules[:2]:  # Show first 2
                print(f"    - {rule.check_id}: {rule.name}")
            if len(rules) > 2:
                print(f"    ... and {len(rules) - 2} more")

    return len(registry.get_all_rules()) > 0


def test_validation_with_sample_file():
    """Test validation with the sample CSV file."""
    print("\n🧪 Testing validation with sample CSV...")

    sample_file = Path(__file__).parent / "sample_data.csv"
    if not sample_file.exists():
        print(f"  ❌ Sample file not found: {sample_file}")
        return False

    with open(sample_file, "rb") as f:
        file_content = f.read()

    engine = ValidationEngine()
    report = engine.validate_file(file_content, "sample_data.csv")

    print(f"  File Hash: {report['file_hash']}")
    print(f"  Status: {report['status']}")
    print(f"  Summary:")
    print(f"    - Total checks: {report['summary']['total_checks']}")
    print(f"    - Passed: {report['summary']['passed_checks']}")
    print(f"    - Failed: {report['summary']['failed_checks']}")
    print(f"    - Pass rate: {report['summary']['pass_rate']:.1f}%")

    print(f"\n  Phase Results:")
    for phase_num, phase_result in report['phases'].items():
        print(f"    Phase {phase_num}: {phase_result['status']} ({len(phase_result['checks'])} checks)")

    # Pretty print first few checks
    print(f"\n  Sample Checks:")
    for phase_num in [1, 2]:
        phase = report['phases'][str(phase_num)]
        for check in phase['checks'][:2]:
            status = "✓" if check['passed'] else "✗"
            print(f"    {status} {check['check_id']}: {check['name']}")

    return report['status'] in ['valid', 'warnings']


def main():
    """Run all tests."""
    print("=" * 60)
    print("DataHub Specs Backend Test Suite")
    print("=" * 60)

    tests = [
        ("Validator Registration", test_validator_registration),
        ("Validation with Sample CSV", test_validation_with_sample_file),
    ]

    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"\n{status}: {test_name}")
        except Exception as e:
            results.append((test_name, False))
            print(f"\n❌ ERROR: {test_name}")
            print(f"  {str(e)}")

    print("\n" + "=" * 60)
    print("Test Summary:")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {test_name}")

    print(f"\nTotal: {passed}/{total} tests passed")

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
