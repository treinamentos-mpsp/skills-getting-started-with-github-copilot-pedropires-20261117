from src import app as app_module


def test_root_redirects_to_static_index(client):
    # Arrange
    url = "/"

    # Act
    response = client.get(url, follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_all_activities(client):
    # Arrange
    expected_names = set(app_module.activities.keys())

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert set(response.json().keys()) == expected_names


def test_signup_adds_participant_to_activity(client):
    # Arrange
    activity_name = "Chess Club"
    email = "new.student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for {activity_name}"
    }
    assert email in app_module.activities[activity_name]["participants"]


def test_signup_for_unknown_activity_returns_404(client):
    # Arrange
    activity_name = "Nonexistent Club"
    email = "student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_signup_same_email_twice_is_currently_accepted(client):
    # Arrange: documents current behavior, the app does not reject duplicates
    activity_name = "Chess Club"
    email = "michael@mergington.edu"
    participants_before = len(app_module.activities[activity_name]["participants"])

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    participants = app_module.activities[activity_name]["participants"]
    assert participants.count(email) == 2
    assert len(participants) == participants_before + 1


def test_signup_beyond_max_participants_is_currently_accepted(client):
    # Arrange: documents current behavior, the app does not enforce max_participants
    activity_name = "Chess Club"
    activity = app_module.activities[activity_name]
    max_participants = activity["max_participants"]
    while len(activity["participants"]) < max_participants:
        activity["participants"].append(f"student{len(activity['participants'])}@mergington.edu")

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": "overflow@mergington.edu"},
    )

    # Assert
    assert response.status_code == 200
    assert len(activity["participants"]) == max_participants + 1
