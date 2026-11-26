"""
Debug script to test authentication flow
"""

from app.utils.auth import authenticate, _hash_password, DEMO_USERS

print("=== AuditGuard Authentication Debug ===\n")

# Test credentials
test_creds = [
    ("admin", "admin123"),
    ("analyst", "analyst123"),
    ("viewer", "viewer123"),
]

print("1. Demo Users in DEMO_USERS dictionary:")
print("-" * 50)
for username, user in DEMO_USERS.items():
    print(f"Username: {username}")
    print(f"  Role: {user.role.value}")
    print(f"  Active: {user.is_active}")
    print(f"  Password Hash: {user.password_hash}")
    print()

print("\n2. Testing password hashing:")
print("-" * 50)
for username, password in test_creds:
    computed_hash = _hash_password(password)
    stored_hash = DEMO_USERS[username].password_hash
    match = computed_hash == stored_hash
    
    print(f"{username} / {password}")
    print(f"  Computed hash: {computed_hash}")
    print(f"  Stored hash:   {stored_hash}")
    print(f"  Match: {match}")
    print()

print("\n3. Testing authenticate() function:")
print("-" * 50)
for username, password in test_creds:
    user = authenticate(username, password)
    if user:
        print(f"✅ {username} / {password} -> SUCCESS")
        print(f"   Role: {user.role.value}, Active: {user.is_active}")
    else:
        print(f"❌ {username} / {password} -> FAILED")
    print()

# Test with wrong password
print("\n4. Testing with incorrect password:")
print("-" * 50)
user = authenticate("admin", "wrongpassword")
if user:
    print(f"❌ SECURITY ISSUE: Wrong password was accepted!")
else:
    print(f"✅ Correctly rejected wrong password")
print()

# Test with inactive user (simulate)
print("\n5. Testing inactive user:")
print("-" * 50)
DEMO_USERS["admin"].is_active = False
user = authenticate("admin", "admin123")
if user:
    print(f"❌ SECURITY ISSUE: Inactive user was accepted!")
else:
    print(f"✅ Correctly rejected inactive user")

# Restore active status
DEMO_USERS["admin"].is_active = True
print()

print("=== Debug Complete ===")
