#!/usr/bin/env python
"""
Simple test for Google Search API
"""

import requests

def test_google_api():
    """Test Google Custom Search API directly"""

    # Test API keys (replace with real keys if available)
    API_KEY = "your_google_api_key_here"
    CX = "your_search_engine_cx_here"

    if API_KEY == "your_google_api_key_here":
        print("Please set real API keys to test Google search")
        return

    query = "test query"
    url = f"https://www.googleapis.com/customsearch/v1?key={API_KEY}&cx={CX}&q={query}&num=3"

    try:
        print("Testing Google Search API...")
        response = requests.get(url, timeout=10)
        print(f"Response status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("SUCCESS: Google API is working!")
            print(f"Total results: {data.get('searchInformation', {}).get('totalResults', 'N/A')}")

            if 'items' in data:
                print("Sample results:")
                for i, item in enumerate(data['items'][:2], 1):
                    print(f"{i}. {item.get('title', 'No title')}")
                    print(f"   Link: {item.get('link', 'No link')}")
        else:
            print(f"ERROR: HTTP {response.status_code}")
            print(response.text[:200])

    except Exception as e:
        print(f"ERROR: {str(e)}")

if __name__ == '__main__':
    test_google_api()
