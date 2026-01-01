#!/usr/bin/env python
"""
Test Google Search functionality in Armin AI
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

from chat.utils import get_armin_ai_instance

def test_google_search():
    """Test Google search functionality"""

    print("Testing Google Search in Armin AI")
    print("=" * 50)

    # Create AI instance with test settings
    ai = get_armin_ai_instance()

    # Test query
    test_query = "news technology Iran today"
    print("Testing query: " + test_query)

    # Perform search
    try:
        results = ai.google_search(test_query, 3)

        if results['success']:
            print("SUCCESS: Google search worked!")
            print("Total results: " + str(results.get('total_results', 'N/A')))
            print("Search time: " + str(results.get('search_time', 'N/A')) + " seconds")
            print("\nResults:")
            print("-" * 30)

            for i, result in enumerate(results['results'], 1):
                print(str(i) + ". " + result['title'])
                print("   Link: " + result['link'])
                print("   Snippet: " + result['snippet'][:100] + "...")
                print()

        else:
            print("FAILED: " + results.get('error', 'Unknown error'))

    except Exception as e:
        print("ERROR: " + str(e))

def test_ai_with_google_search():
    """Test AI with automatic Google search"""

    print("\nTesting AI with automatic Google search")
    print("=" * 50)

    ai = get_armin_ai_instance()

    # Test message that should trigger Google search
    test_message = "اخبار کرونا در ایران امروز چطور است؟"

    print(f"Test message: {test_message}")

    try:
        response = ai.chat(test_message, context=[], expert_mode=None, auto_search=True)

        if response['success']:
            print("SUCCESS: AI responded with Google search")
            print(f"Used search: {response.get('used_search', False)}")
            print(f"Response length: {len(response['response'])} characters")
            print(f"Response preview: {response['response'][:200]}...")

        else:
            print(f"FAILED: {response.get('error', 'Unknown error')}")

    except Exception as e:
        print(f"ERROR: {str(e)}")

if __name__ == '__main__':
    test_google_search()
    test_ai_with_google_search()
