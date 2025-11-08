#!/usr/bin/env python3
"""Test script for API"""

import requests
import json

# Test student ID
STUDENT_ID = "7e09ab69-2a14-4c19-867e-2a7e2ffb6279"
API_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("🔍 Testing health endpoint...")
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_assessment_message():
    """Test assessment message endpoint"""
    print("🔍 Testing assessment message endpoint...")

    data = {
        "student_id": STUDENT_ID,
        "message": "Hi Coach Jenny! I am Sarah and I want to apply to Stanford."
    }

    try:
        response = requests.post(
            f"{API_URL}/api/assessment/message",
            json=data,
            timeout=30
        )

        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print(f"Agent: {result.get('agent')}")
            print(f"Facts Collected: {result.get('facts_collected')}")
            print(f"Response Preview: {result.get('response', '')[:200]}...")
        else:
            print(f"Error: {response.text}")

    except Exception as e:
        print(f"Exception: {e}")
    print()

def test_assessment_status():
    """Test assessment status endpoint"""
    print("🔍 Testing assessment status endpoint...")
    response = requests.get(f"{API_URL}/api/assessment/status/{STUDENT_ID}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

if __name__ == "__main__":
    print("=" * 60)
    print("IvyLevel API Test Suite")
    print("=" * 60)
    print()

    test_health()
    test_assessment_message()
    test_assessment_status()

    print("=" * 60)
    print("✅ All tests complete!")
    print("=" * 60)
