
from auth.authentication import register_user, login_user

# Register a user
success, message = register_user(
    username="Vamshi",
    email="vamshi@example.com",
    password="Test@12345"
)

print("Registration:", message)

# Login
success, user = login_user(
    email="vamshi@example.com",
    password="Test@12345"
)

if success:
    print("Login successful!")
    print("Username:", user["username"])
else:
    print("Invalid email or password.")
