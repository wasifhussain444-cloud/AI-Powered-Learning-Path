"""
Test Examples for AI-Powered Personalized Learning Path Generator
Author: Ahmed Ziauddin
Powered by: EnochTech

This file contains two comprehensive test cases to demonstrate the application's functionality.
"""

import requests
import json
import sys
from typing import Dict, Any

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# API endpoint
API_URL = "http://localhost:8000"

def print_separator():
    print("\n" + "="*80 + "\n")

def print_learning_path(response_data: Dict[str, Any]):
    """Pretty print the learning path results"""
    print(f"Student Name: {response_data['student_name']}")
    print(f"Personalization Score: {response_data['personalization_score']}%")
    print(f"Total Duration: {response_data['total_duration_weeks']} weeks")
    print(f"\nReasoning: {response_data['reasoning']}")
    print(f"\nRecommended Courses ({len(response_data['recommended_courses'])} courses):")
    print("-" * 80)

    for idx, course in enumerate(response_data['recommended_courses'], 1):
        print(f"\n{idx}. {course['title']}")
        print(f"   Category: {course['category']}")
        print(f"   Difficulty: {course['difficulty']}")
        print(f"   Duration: {course['duration_hours']} hours")
        print(f"   Rating: {course['rating']}/5.0")
        print(f"   Skills: {', '.join(course['skills_covered'])}")
        if course['prerequisites']:
            print(f"   Prerequisites: {', '.join(course['prerequisites'])}")

def test_example_1_beginner_data_science():
    """
    Test Case 1: Beginner Student Interested in Data Science

    Profile:
    - Name: Sarah Johnson
    - Level: Beginner
    - Interests: Data Science, Machine Learning, Python
    - Learning Style: Visual
    - Goals: Get a job in AI, Build ML projects
    - Available Time: 15 hours/week
    - Preferred Difficulty: Medium
    """
    print_separator()
    print("TEST CASE 1: Beginner Student - Data Science Path")
    print_separator()

    student_profile = {
        "name": "Sarah Johnson",
        "current_level": "beginner",
        "interests": ["Data Science", "Machine Learning", "Python"],
        "learning_style": "visual",
        "goals": ["Get a job in AI", "Build ML projects"],
        "available_hours_per_week": 15,
        "preferred_difficulty": "intermediate"
    }

    print("Student Profile:")
    print(json.dumps(student_profile, indent=2))
    print("\nSending request to API...")

    try:
        response = requests.post(
            f"{API_URL}/generate-learning-path",
            json=student_profile,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            print("\nSUCCESS! Learning path generated.")
            print_separator()
            result = response.json()
            print_learning_path(result)
            print_separator()
            print("Test Case 1: PASSED ✓")
            return True
        else:
            print(f"\nERROR: API returned status code {response.status_code}")
            print(f"Response: {response.text}")
            print_separator()
            print("Test Case 1: FAILED ✗")
            return False

    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to API. Make sure the backend is running on http://localhost:8000")
        print_separator()
        print("Test Case 1: FAILED ✗")
        return False
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        print_separator()
        print("Test Case 1: FAILED ✗")
        return False

def test_example_2_intermediate_web_developer():
    """
    Test Case 2: Intermediate Student Interested in Web Development

    Profile:
    - Name: Michael Chen
    - Level: Intermediate
    - Interests: Web Development, React, Full Stack
    - Learning Style: Kinesthetic (hands-on)
    - Goals: Build a portfolio website, Become a full-stack developer
    - Available Time: 20 hours/week
    - Preferred Difficulty: Advanced
    """
    print_separator()
    print("TEST CASE 2: Intermediate Student - Web Development Path")
    print_separator()

    student_profile = {
        "name": "Michael Chen",
        "current_level": "intermediate",
        "interests": ["Web Development", "React", "Full Stack"],
        "learning_style": "kinesthetic",
        "goals": ["Build a portfolio website", "Become a full-stack developer"],
        "available_hours_per_week": 20,
        "preferred_difficulty": "advanced"
    }

    print("Student Profile:")
    print(json.dumps(student_profile, indent=2))
    print("\nSending request to API...")

    try:
        response = requests.post(
            f"{API_URL}/generate-learning-path",
            json=student_profile,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            print("\nSUCCESS! Learning path generated.")
            print_separator()
            result = response.json()
            print_learning_path(result)
            print_separator()
            print("Test Case 2: PASSED ✓")
            return True
        else:
            print(f"\nERROR: API returned status code {response.status_code}")
            print(f"Response: {response.text}")
            print_separator()
            print("Test Case 2: FAILED ✗")
            return False

    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to API. Make sure the backend is running on http://localhost:8000")
        print_separator()
        print("Test Case 2: FAILED ✗")
        return False
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        print_separator()
        print("Test Case 2: FAILED ✗")
        return False

def test_api_health():
    """Test if the API is healthy and responding"""
    print_separator()
    print("PRELIMINARY CHECK: Testing API Health")
    print_separator()

    try:
        response = requests.get(f"{API_URL}/health")
        if response.status_code == 200:
            print("✓ API is healthy and responding")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"✗ API health check failed with status code {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to API. Please ensure:")
        print("  1. Docker Desktop is running")
        print("  2. The application is started (run start.bat)")
        print("  3. Backend is accessible at http://localhost:8000")
        return False
    except Exception as e:
        print(f"✗ Error during health check: {str(e)}")
        return False

def run_all_tests():
    """Run all test cases"""
    print("\n" + "="*80)
    print(" AI-POWERED PERSONALIZED LEARNING PATH GENERATOR - TEST SUITE")
    print(" Author: Ahmed Ziauddin | Powered by: EnochTech")
    print("="*80)

    # Check API health first
    if not test_api_health():
        print("\n" + "="*80)
        print("TESTS ABORTED: API is not accessible")
        print("="*80)
        return

    # Run test cases
    results = []
    results.append(("Test Case 1 - Beginner Data Science", test_example_1_beginner_data_science()))
    results.append(("Test Case 2 - Intermediate Web Development", test_example_2_intermediate_web_developer()))

    # Print summary
    print_separator()
    print("TEST SUMMARY")
    print_separator()

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "PASSED ✓" if result else "FAILED ✗"
        print(f"{test_name}: {status}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed successfully! 🎉")
    else:
        print(f"\n⚠️ {total - passed} test(s) failed")

    print_separator()

if __name__ == "__main__":
    run_all_tests()
