import pytest


def test_root_redirects_to_the_app(client):
    # Arrange
    path = "/"

    # Act
    response = client.get(path, follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_details(client, activity_data):
    # Arrange
    path = "/activities"

    # Act
    response = client.get(path)

    # Assert
    assert response.status_code == 200
    assert response.json() == activity_data


def test_signup_adds_participant(client, activity_data):
    # Arrange
    email = "new@example.com"

    # Act
    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for Chess Club"
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com", "other@example.com", email
    ]
    assert activity_data["Art Club"]["participants"] == ["student@example.com"]


def test_signup_rejects_duplicate_participant(client, activity_data):
    # Arrange
    email = "student@example.com"

    # Act
    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activity_data["Chess Club"]["participants"] == [email, "other@example.com"]


def test_signup_unknown_activity_returns_not_found(client, activity_data):
    # Arrange
    email = "new@example.com"

    # Act
    response = client.post("/activities/Missing/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com", "other@example.com"
    ]


@pytest.mark.parametrize("method", ["post", "delete"])
def test_signup_and_unregister_require_email(client, activity_data, method):
    # Arrange
    request = getattr(client, method)

    # Act
    response = request("/activities/Chess%20Club/signup")

    # Assert
    assert response.status_code == 422
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com", "other@example.com"
    ]
