import pytest
from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)

def test_root_redirect():
    # Arrange: No special setup needed
    
    # Act: Make GET request to root
    response = client.get("/", follow_redirects=False)
    
    # Assert: Check redirect status and location
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"

def test_get_activities():
    # Arrange: No special setup needed
    
    # Act: Fetch all activities
    response = client.get("/activities")
    
    # Assert: Check response structure and content
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "Programming Class" in data
    # Check structure of one activity
    chess_club = data["Chess Club"]
    assert "description" in chess_club
    assert "schedule" in chess_club
    assert "max_participants" in chess_club
    assert "participants" in chess_club
    assert isinstance(chess_club["participants"], list)

def test_signup_success():
    # Arrange: Use a unique email for this test
    
    # Act: Sign up for an activity
    response = client.post("/activities/Chess Club/signup", params={"email": "test@example.com"})
    
    # Assert: Check success response and message
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "Signed up test@example.com for Chess Club" in data["message"]

def test_signup_activity_not_found():
    # Arrange: Use a non-existent activity name
    
    # Act: Attempt to sign up for non-existent activity
    response = client.post("/activities/Nonexistent Activity/signup", params={"email": "test@example.com"})
    
    # Assert: Check 404 error response
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "Activity not found" in data["detail"]

def test_signup_already_signed_up():
    # Arrange: First sign up the student
    client.post("/activities/Programming Class/signup", params={"email": "duplicate@example.com"})
    
    # Act: Attempt to sign up the same student again
    response = client.post("/activities/Programming Class/signup", params={"email": "duplicate@example.com"})
    
    # Assert: Check 400 error for duplicate signup
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Student already signed up for this activity" in data["detail"]

def test_unregister_success():
    # Arrange: First sign up the student
    client.post("/activities/Gym Class/signup", params={"email": "unregister@example.com"})
    
    # Act: Unregister the student
    response = client.delete("/activities/Gym Class/signup", params={"email": "unregister@example.com"})
    
    # Assert: Check success response and message
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "Unregistered unregister@example.com from Gym Class" in data["message"]

def test_unregister_activity_not_found():
    # Arrange: Use a non-existent activity name
    
    # Act: Attempt to unregister from non-existent activity
    response = client.delete("/activities/Nonexistent Activity/signup", params={"email": "test@example.com"})
    
    # Assert: Check 404 error response
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "Activity not found" in data["detail"]

def test_unregister_not_signed_up():
    # Arrange: Use an email not signed up for the activity
    
    # Act: Attempt to unregister a student who isn't signed up
    response = client.delete("/activities/Basketball Team/signup", params={"email": "notsigned@example.com"})
    
    # Assert: Check 400 error response
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Student not signed up for this activity" in data["detail"]