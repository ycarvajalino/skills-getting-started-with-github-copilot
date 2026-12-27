import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def test_email():
    email = "pytest-student@mergington.edu"
    for activity in activities.values():
        while email in activity["participants"]:
            activity["participants"].remove(email)

    yield email

    for activity in activities.values():
        while email in activity["participants"]:
            activity["participants"].remove(email)


def test_signup_adds_participant(client, test_email):
    # Arrange
    activity_name = "Chess Club"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": test_email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {test_email} for {activity_name}"
    }
    assert test_email in activities[activity_name]["participants"]


def test_signup_rejects_duplicate_participant(client, test_email):
    # Arrange
    activity_name = "Chess Club"
    activities[activity_name]["participants"].append(test_email)

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": test_email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"
    assert activities[activity_name]["participants"].count(test_email) == 1


def test_signup_rejects_unknown_activity(client, test_email):
    # Arrange
    activity_name = "Unknown Club"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": test_email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client, test_email):
    # Arrange
    activity_name = "Chess Club"
    activities[activity_name]["participants"].append(test_email)

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": test_email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {test_email} from {activity_name}"
    }
    assert test_email not in activities[activity_name]["participants"]


def test_unregister_rejects_missing_participant(client, test_email):
    # Arrange
    activity_name = "Chess Club"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": test_email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_rejects_unknown_activity(client, test_email):
    # Arrange
    activity_name = "Unknown Club"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": test_email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
