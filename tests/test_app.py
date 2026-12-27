from fastapi.testclient import TestClient

from src.app import activities, app


def test_signup_refresh_and_unregister_participant():
    activity_name = "Chess Club"
    email = "signup-refresh-test@mergington.edu"
    client = TestClient(app)

    try:
        signup = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        assert signup.status_code == 200
        assert email in client.get("/activities").json()[activity_name]["participants"]

        duplicate_signup = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        assert duplicate_signup.status_code == 400

        unregister = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        assert unregister.status_code == 200
        assert email not in client.get("/activities").json()[activity_name]["participants"]

        missing_unregister = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        assert missing_unregister.status_code == 404
    finally:
        participants = activities[activity_name]["participants"]
        while email in participants:
            participants.remove(email)
