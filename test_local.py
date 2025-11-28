#!/usr/bin/env python3
"""
Local testing script for the LLM Quiz Solver
Run this to test your endpoint locally before deploying
"""

import requests
import json
import sys
import os

def test_health_endpoint(base_url):
    """Test the health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health", timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_invalid_secret(base_url, email):
    """Test with invalid secret (should return 403)"""
    print("\nTesting invalid secret...")
    payload = {
        "email": email,
        "secret": "wrong-secret",
        "url": "https://example.com/quiz"
    }
    try:
        response = requests.post(f"{base_url}/quiz", json=payload, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 403
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_invalid_json(base_url):
    """Test with invalid JSON (should return 400)"""
    print("\nTesting invalid JSON...")
    try:
        response = requests.post(
            f"{base_url}/quiz",
            data="not a json",
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"Status Code: {response.status_code}")
        return response.status_code == 400
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_demo_quiz(base_url, email, secret):
    """Test with demo quiz URL"""
    print("\nTesting demo quiz...")
    payload = {
        "email": email,
        "secret": secret,
        "url": "https://tds-llm-analysis.s-anand.net/demo"
    }
    try:
        print("Sending request (this may take a minute)...")
        response = requests.post(f"{base_url}/quiz", json=payload, timeout=300)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    # Configuration
    BASE_URL = os.environ.get('BASE_URL', 'http://localhost:7860')
    EMAIL = os.environ.get('STUDENT_EMAIL', 'your-email@example.com')
    SECRET = os.environ.get('SECRET_KEY', 'your-secret-key')
    
    print("="*60)
    print("LLM Quiz Solver - Local Testing Script")
    print("="*60)
    print(f"Base URL: {BASE_URL}")
    print(f"Email: {EMAIL}")
    print(f"Secret: {'*' * len(SECRET)}")
    print("="*60)
    
    # Run tests
    tests = [
        ("Health Check", lambda: test_health_endpoint(BASE_URL)),
        ("Invalid Secret", lambda: test_invalid_secret(BASE_URL, EMAIL)),
        ("Invalid JSON", lambda: test_invalid_json(BASE_URL)),
        ("Demo Quiz", lambda: test_demo_quiz(BASE_URL, EMAIL, SECRET)),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        try:
            passed = test_func()
            results.append((test_name, passed))
            print(f"{'✓' if passed else '✗'} {test_name}: {'PASSED' if passed else 'FAILED'}")
        except Exception as e:
            results.append((test_name, False))
            print(f"✗ {test_name}: ERROR - {e}")
    
    # Summary
    print(f"\n{'='*60}")
    print("Test Summary")
    print("="*60)
    for test_name, passed in results:
        print(f"{'✓' if passed else '✗'} {test_name}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All tests passed! Your endpoint is ready for deployment.")
        sys.exit(0)
    else:
        print("\n⚠️ Some tests failed. Please fix the issues before deploying.")
        sys.exit(1)

if __name__ == "__main__":
    main()