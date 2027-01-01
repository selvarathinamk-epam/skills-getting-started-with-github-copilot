import pytest
from fastapi.testclient import TestClient

from src import app as app_module


ACTIVITY_NAME = "Chess Club"
EXISTING_EMAIL = "student@mergington.edu"
NEW_EMAIL = "new-student@mergington.edu"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        app_module,
        "activities",
        {
            ACTIVITY_NAME: {
                "description": "Practice chess",
                "schedule": "Fridays",
                "max_participants": 12,
                "participants": [EXISTING_EMAIL],
            }
        },
    )
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_get_activities_returns_current_activities(client):
    # Arrange
    endpoint = "/activities"

    # Act
    response = client.get(endpoint)

    # Assert
    assert response.status_code == 200
    assert response.json()[ACTIVITY_NAME]["participants"] == [EXISTING_EMAIL]


def test_signup_adds_student_to_activity(client):
    # Arrange
    endpoint = f"/activities/{ACTIVITY_NAME}/signup"
    params = {"email": NEW_EMAIL}

    # Act
    response = client.post(endpoint, params=params)

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {NEW_EMAIL} for {ACTIVITY_NAME}"
    }
    participants = client.get("/activities").json()[ACTIVITY_NAME]["participants"]
    assert NEW_EMAIL in participants


def test_signup_returns_not_found_for_unknown_activity(client):
    # Arrange
    endpoint = "/activities/Unknown/signup"
    params = {"email": NEW_EMAIL}

    # Act
    response = client.post(endpoint, params=params)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_rejects_duplicate_registration(client):
    # Arrange
    endpoint = f"/activities/{ACTIVITY_NAME}/signup"
    params = {"email": EXISTING_EMAIL}

    # Act
    response = client.post(endpoint, params=params)

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_unregister_removes_student_from_activity(client):
    # Arrange
    endpoint = f"/activities/{ACTIVITY_NAME}/signup"
    params = {"email": EXISTING_EMAIL}

    # Act
    response = client.delete(endpoint, params=params)

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {EXISTING_EMAIL} from {ACTIVITY_NAME}"
    }
    participants = client.get("/activities").json()[ACTIVITY_NAME]["participants"]
    assert EXISTING_EMAIL not in participants


def test_unregister_returns_not_found_for_unknown_activity(client):
    # Arrange
    endpoint = "/activities/Unknown/signup"
    params = {"email": EXISTING_EMAIL}

    # Act
    response = client.delete(endpoint, params=params)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_returns_not_found_for_unregistered_student(client):
    # Arrange
    endpoint = f"/activities/{ACTIVITY_NAME}/signup"
    params = {"email": NEW_EMAIL}

    # Act
    response = client.delete(endpoint, params=params)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
