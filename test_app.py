#!/usr/bin/env python
"""
Armin AI - Test Script
Test basic functionality of the application
"""

import os
import sys
import django
from pathlib import Path

# Add project root to Python path
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# Configure Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'armin_ai.settings')
django.setup()

def test_imports():
    """Test all important imports"""
    try:
        from chat.utils import get_armin_ai_instance
        from file_analyzer.models import UploadedFile
        from image_generator.models import GeneratedImage
        from content_creator.models import GeneratedContent
        from expert_assistant.views import api_expert_chat
        print("All imports successful")
        return True
    except ImportError as e:
        print(f"Import error: {e}")
        return False

def test_database():
    """Test database connection"""
    try:
        from django.db import connection
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        if result:
            print("Database connection successful")
            return True
        else:
            print("Database query failed")
            return False
    except Exception as e:
        print(f"Database error: {e}")
        return False

def test_static_files():
    """Test static files collection"""
    try:
        from django.core.management import execute_from_command_line
        from io import StringIO

        # Capture output
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()

        try:
            execute_from_command_line(['manage.py', 'collectstatic', '--noinput', '--dry-run'])
            output = captured_output.getvalue()
            if 'static files copied' in output.lower() or 'files would be' in output.lower():
                print("Static files collection working")
                return True
            else:
                print("Static files collection issue")
                return False
        finally:
            sys.stdout = old_stdout

    except Exception as e:
        print(f"Static files test error: {e}")
        return False

def main():
    """Run all tests"""
    print("Armin AI - Test Suite")
    print("=" * 50)

    tests = [
        ("Imports", test_imports),
        ("Database", test_database),
        ("Static Files", test_static_files),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\nTesting {test_name}...")
        if test_func():
            passed += 1
            print(f"[PASS] {test_name}")
        else:
            print(f"[FAIL] {test_name}")

    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} passed")

    if passed == total:
        print("SUCCESS: All tests passed! Application is ready for deployment.")
        return 0
    else:
        print("WARNING: Some tests failed. Please check the issues above.")
        return 1

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
