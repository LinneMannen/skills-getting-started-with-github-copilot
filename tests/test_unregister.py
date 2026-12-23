def test_unregister_removes_only_the_requested_registration(client, activity_data):
    # Arrange
    email = "student@example.com"

    # Act
    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Unregistered {email} from Chess Club"
    assert activity_data["Chess Club"]["participants"] == ["other@example.com"]
    assert activity_data["Art Club"]["participants"] == [email]


def test_unregister_unknown_activity_returns_not_found(client, activity_data):
    # Arrange
    email = "student@example.com"

    # Act
    response = client.delete("/activities/Missing/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activity_data["Chess Club"]["participants"] == [email, "other@example.com"]


def test_unregister_unknown_participant_returns_not_found(client, activity_data):
    # Arrange
    email = "missing@example.com"

    # Act
    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student not signed up for this activity"
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com", "other@example.com"
    ]
