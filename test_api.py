"""
API Testing Script
Demonstrates all endpoints of the Secure Authentication API
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

# Store token globally for authenticated requests
auth_token = None


def print_section(title):
    """Print formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_response(response):
    """Print formatted API response"""
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")


def test_api_info():
    """Test API information endpoint"""
    print_section("1. API Information")
    
    response = requests.get("http://localhost:5000/")
    print_response(response)
    return response.status_code == 200


def test_register():
    """Test user registration"""
    print_section("2. User Registration")
    
    print("\n[Test 2.1] Register with weak password (should fail)")
    response = requests.post(f"{BASE_URL}/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "weak"
    })
    print_response(response)
    
    print("\n[Test 2.2] Register with valid data (should succeed)")
    response = requests.post(f"{BASE_URL}/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "SecurePass123!",
        "first_name": "Test",
        "last_name": "User"
    })
    print_response(response)
    
    if response.status_code == 201:
        global auth_token
        auth_token = response.json()['token']
        print(f"\n✓ Registration successful! Token saved.")
        return True
    return False


def test_register_duplicate():
    """Test registering duplicate user"""
    print_section("3. Duplicate Registration (Should Fail)")
    
    response = requests.post(f"{BASE_URL}/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "SecurePass123!"
    })
    print_response(response)
    return response.status_code == 409


def test_login():
    """Test user login"""
    print_section("4. User Login")
    
    print("\n[Test 4.1] Login with wrong password (should fail)")
    response = requests.post(f"{BASE_URL}/login", json={
        "username": "testuser",
        "password": "WrongPassword123!"
    })
    print_response(response)
    
    print("\n[Test 4.2] Login with correct credentials (should succeed)")
    response = requests.post(f"{BASE_URL}/login", json={
        "username": "testuser",
        "password": "SecurePass123!"
    })
    print_response(response)
    
    if response.status_code == 200:
        global auth_token
        auth_token = response.json()['token']
        print(f"\n✓ Login successful! New token saved.")
        return True
    return False


def test_get_profile():
    """Test getting user profile"""
    print_section("5. Get User Profile")
    
    print("\n[Test 5.1] Get profile without token (should fail)")
    response = requests.get(f"{BASE_URL}/profile")
    print_response(response)
    
    print("\n[Test 5.2] Get profile with valid token (should succeed)")
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = requests.get(f"{BASE_URL}/profile", headers=headers)
    print_response(response)
    return response.status_code == 200


def test_update_profile():
    """Test updating user profile"""
    print_section("6. Update User Profile")
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = requests.put(f"{BASE_URL}/profile", 
        headers=headers,
        json={
            "first_name": "Updated",
            "last_name": "Name",
            "email": "newemail@example.com"
        }
    )
    print_response(response)
    return response.status_code == 200


def test_change_password():
    """Test changing password"""
    print_section("7. Change Password")
    
    print("\n[Test 7.1] Change with wrong current password (should fail)")
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = requests.post(f"{BASE_URL}/change-password",
        headers=headers,
        json={
            "current_password": "WrongPassword123!",
            "new_password": "NewSecurePass123!"
        }
    )
    print_response(response)
    
    print("\n[Test 7.2] Change with correct current password (should succeed)")
    response = requests.post(f"{BASE_URL}/change-password",
        headers=headers,
        json={
            "current_password": "SecurePass123!",
            "new_password": "NewSecurePass123!"
        }
    )
    print_response(response)
    
    if response.status_code == 200:
        print("\n✓ Password changed successfully!")
        return True
    return False


def test_login_new_password():
    """Test login with new password"""
    print_section("8. Login with New Password")
    
    response = requests.post(f"{BASE_URL}/login", json={
        "username": "testuser",
        "password": "NewSecurePass123!"
    })
    print_response(response)
    
    if response.status_code == 200:
        global auth_token
        auth_token = response.json()['token']
        print(f"\n✓ Login with new password successful!")
        return True
    return False


def test_verify_token():
    """Test token verification"""
    print_section("9. Verify Token")
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = requests.get(f"{BASE_URL}/verify", headers=headers)
    print_response(response)
    return response.status_code == 200


def test_invalid_token():
    """Test with invalid token"""
    print_section("10. Test Invalid Token")
    
    headers = {"Authorization": "Bearer invalid_token_here"}
    response = requests.get(f"{BASE_URL}/profile", headers=headers)
    print_response(response)
    return response.status_code == 401


def test_delete_account():
    """Test account deletion"""
    print_section("11. Delete Account")
    
    print("\nAre you sure you want to test account deletion?")
    print("This will permanently delete the test user.")
    choice = input("Type 'yes' to proceed: ").strip().lower()
    
    if choice != 'yes':
        print("Skipping account deletion test.")
        return True
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = requests.delete(f"{BASE_URL}/account", headers=headers)
    print_response(response)
    
    if response.status_code == 200:
        print("\n✓ Account deleted successfully!")
        return True
    return False


def run_all_tests():
    """Run all API tests"""
    print("\n" + "=" * 70)
    print("  SECURE AUTHENTICATION API - TESTING SUITE")
    print("=" * 70)
    print("\nMake sure the Flask app is running (python app.py)")
    input("Press Enter to start testing...")
    
    tests = [
        ("API Info", test_api_info),
        ("Registration", test_register),
        ("Duplicate Registration", test_register_duplicate),
        ("Login", test_login),
        ("Get Profile", test_get_profile),
        ("Update Profile", test_update_profile),
        ("Change Password", test_change_password),
        ("Login with New Password", test_login_new_password),
        ("Verify Token", test_verify_token),
        ("Invalid Token", test_invalid_token),
        ("Delete Account", test_delete_account)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except requests.exceptions.ConnectionError:
            print(f"\n❌ Error: Cannot connect to server")
            print("   Please make sure the Flask app is running:")
            print("   python app.py")
            return
        except Exception as e:
            print(f"\n❌ Error in {test_name}: {str(e)}")
            results.append((test_name, False))
    
    # Print summary
    print_section("TEST RESULTS SUMMARY")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")


if __name__ == "__main__":
    run_all_tests()
