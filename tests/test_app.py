import pytest

SIGNUP_URL = "/activities/Chess Club/signup"
UNKNOWN_ACTIVITY_URL = "/activities/Unknown Club/signup"
EXISTING_PARTICIPANTS = ["michael@mergington.edu", "daniel@mergington.edu"]
NEW_STUDENT = "new.student@mergington.edu"


def get_participants(client):
    return client.get("/activities").json()["Chess Club"]["participants"]


def test_root_redirects_to_web_page(client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.is_redirect
    assert response.headers["location"] == expected_location


def test_get_activities_returns_activity_details(client):
    # Arrange
    expected_chess_club = {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": EXISTING_PARTICIPANTS,
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()["Chess Club"] == expected_chess_club


def test_signup_adds_new_student(client):
    # Arrange
    params = {"email": NEW_STUDENT}

    # Act
    response = client.post(SIGNUP_URL, params=params)

    # Assert
    assert response.status_code == 200
    assert get_participants(client) == [*EXISTING_PARTICIPANTS, NEW_STUDENT]


def test_signup_rejects_duplicate_student(client):
    # Arrange
    params = {"email": NEW_STUDENT}
    client.post(SIGNUP_URL, params=params)

    # Act
    response = client.post(SIGNUP_URL, params=params)

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert get_participants(client).count(NEW_STUDENT) == 1


def test_signup_rejects_unknown_activity(client):
    # Arrange
    params = {"email": NEW_STUDENT}

    # Act
    response = client.post(UNKNOWN_ACTIVITY_URL, params=params)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_only_that_student(client):
    # Arrange
    removed, remaining = EXISTING_PARTICIPANTS

    # Act
    response = client.delete(SIGNUP_URL, params={"email": removed})

    # Assert
    assert response.status_code == 200
    assert get_participants(client) == [remaining]


def test_unregister_rejects_student_not_signed_up(client):
    # Arrange
    params = {"email": NEW_STUDENT}

    # Act
    response = client.delete(SIGNUP_URL, params=params)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert get_participants(client) == EXISTING_PARTICIPANTS


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    params = {"email": EXISTING_PARTICIPANTS[0]}

    # Act
    response = client.delete(UNKNOWN_ACTIVITY_URL, params=params)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


@pytest.mark.parametrize("path", ["/activities", "/static/app.js"])
def test_responses_require_cache_revalidation(client, path):
    # Arrange
    expected_cache_control = "no-cache"

    # Act
    response = client.get(path)

    # Assert
    assert response.status_code == 200
    assert response.headers["cache-control"] == expected_cache_control
