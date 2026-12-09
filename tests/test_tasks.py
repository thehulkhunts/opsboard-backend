def test_create_task(client):
    payload = {
        "title": "Learn FastAPI testing",
        "description": "Write automated API tests using pytest",
    }

    response = client.post("/api/v1/tasks", json=payload)

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["completed"] is False


def test_get_tasks(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "First test task",
            "description": "Testing task retrieval",
        },
    )

    response = client.get("/api/v1/tasks")

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 1
    assert data["total"] == 1
    assert data["skip"] == 0
    assert data["limit"] == 20
    assert data["items"][0]["title"] == "First test task"
    assert data["items"][0]["completed"] is False


def test_get_tasks_with_custom_limit(client):
    for number in range(5):
        response = client.post(
            "/api/v1/tasks",
            json={
                "title": f"Pagination task {number}",
                "description": "Testing custom page size",
            },
        )
        assert response.status_code == 201

    response = client.get("/api/v1/tasks?skip=0&limit=2")

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["skip"] == 0
    assert data["limit"] == 2


def test_get_tasks_second_page(client):
    for number in range(5):
        response = client.post(
            "/api/v1/tasks",
            json={
                "title": f"Page task {number}",
                "description": "Testing second page",
            },
        )
        assert response.status_code == 201

    response = client.get("/api/v1/tasks?skip=2&limit=2")

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["skip"] == 2
    assert data["limit"] == 2
    assert data["items"][0]["title"] == "Page task 2"
    assert data["items"][1]["title"] == "Page task 3"


def test_get_tasks_beyond_available_records(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Available task",
            "description": "Testing empty pagination result",
        },
    )

    response = client.get("/api/v1/tasks?skip=10&limit=5")

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["total"] == 1
    assert data["skip"] == 10
    assert data["limit"] == 5


def test_get_tasks_with_invalid_skip(client):
    response = client.get("/api/v1/tasks?skip=-1")

    assert response.status_code == 422


def test_get_tasks_with_invalid_limit(client):
    zero_limit_response = client.get("/api/v1/tasks?limit=0")
    excessive_limit_response = client.get("/api/v1/tasks?limit=101")

    assert zero_limit_response.status_code == 422
    assert excessive_limit_response.status_code == 422


# Completion status filtering tests.


def test_get_tasks_filter_completed_true(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Completed task",
            "description": "This task is finished",
            "completed": True,
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Incomplete task",
            "description": "This task is pending",
            "completed": False,
        },
    )

    response = client.get("/api/v1/tasks?completed=true")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "Completed task"
    assert data["items"][0]["completed"] is True


def test_get_tasks_filter_completed_false(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Completed task",
            "description": "This task is finished",
            "completed": True,
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Pending task",
            "description": "This task is not finished",
            "completed": False,
        },
    )

    response = client.get("/api/v1/tasks?completed=false")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "Pending task"
    assert data["items"][0]["completed"] is False


# Task search tests.


def test_search_tasks_by_title(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Configure monitoring",
            "description": "Configure application settings",
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Deploy application",
            "description": "Deploy the backend",
        },
    )

    response = client.get("/api/v1/tasks?search=monitoring")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "Configure monitoring"


def test_search_tasks_by_description(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Configure infrastructure",
            "description": "Set up Kubernetes monitoring",
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Deploy application",
            "description": "Deploy the backend",
        },
    )

    response = client.get("/api/v1/tasks?search=Kubernetes")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["title"] == "Configure infrastructure"


def test_search_tasks_is_case_insensitive(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Docker Deployment",
            "description": "Deploy application using Docker",
        },
    )

    response = client.get("/api/v1/tasks?search=dOcKeR")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["title"] == "Docker Deployment"


def test_search_tasks_with_no_matches(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Deploy application",
            "description": "Deploy the backend",
        },
    )

    response = client.get("/api/v1/tasks?search=nonexistent")

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["total"] == 0


def test_search_tasks_with_empty_search(client):
    response = client.get("/api/v1/tasks?search=")

    assert response.status_code == 422


# Combined filtering and pagination tests.


def test_get_tasks_with_combined_filters(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Docker monitoring",
            "description": "Configure monitoring",
            "completed": False,
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Docker deployment",
            "description": "Deploy application",
            "completed": True,
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Application monitoring",
            "description": "Monitor application health",
            "completed": False,
        },
    )

    response = client.get("/api/v1/tasks?completed=false&search=monitoring")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert len(data["items"]) == 2

    for task in data["items"]:
        assert task["completed"] is False
        assert (
            "monitoring" in task["title"].lower()
            or "monitoring" in (task["description"] or "").lower()
        )


def test_get_tasks_pagination_after_filtering(client):
    for number in range(5):
        client.post(
            "/api/v1/tasks",
            json={
                "title": f"Monitoring task {number}",
                "description": "Configure application monitoring",
                "completed": False,
            },
        )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Completed monitoring task",
            "description": "Monitoring is completed",
            "completed": True,
        },
    )

    response = client.get(
        "/api/v1/tasks?completed=false&search=monitoring&skip=2&limit=2"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["skip"] == 2
    assert data["limit"] == 2

    assert data["items"][0]["title"] == "Monitoring task 2"
    assert data["items"][1]["title"] == "Monitoring task 3"


def test_get_tasks_filtering_returns_filtered_total(client):
    for number in range(4):
        client.post(
            "/api/v1/tasks",
            json={
                "title": f"Monitoring task {number}",
                "description": "Application monitoring",
                "completed": False,
            },
        )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Completed deployment",
            "description": "Deployment finished",
            "completed": True,
        },
    )

    response = client.get("/api/v1/tasks?completed=false&search=monitoring&limit=2")

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 2
    assert data["total"] == 4
    assert data["limit"] == 2


# Task sorting tests.


def test_get_tasks_sort_by_id_ascending(client):
    for number in range(3):
        client.post(
            "/api/v1/tasks",
            json={
                "title": f"Task {number}",
                "description": "Testing ID sorting",
            },
        )

    response = client.get("/api/v1/tasks?sort_by=id&sort_order=asc")

    assert response.status_code == 200

    items = response.json()["items"]
    task_ids = [task["id"] for task in items]

    assert task_ids == sorted(task_ids)


def test_get_tasks_sort_by_id_descending(client):
    for number in range(3):
        client.post(
            "/api/v1/tasks",
            json={
                "title": f"Task {number}",
                "description": "Testing ID sorting",
            },
        )

    response = client.get("/api/v1/tasks?sort_by=id&sort_order=desc")

    assert response.status_code == 200

    items = response.json()["items"]
    task_ids = [task["id"] for task in items]

    assert task_ids == sorted(task_ids, reverse=True)


def test_get_tasks_sort_by_title_ascending(client):
    titles = ["Zebra task", "Alpha task", "Middle task"]

    for title in titles:
        client.post(
            "/api/v1/tasks",
            json={"title": title, "description": "Testing title sorting"},
        )

    response = client.get("/api/v1/tasks?sort_by=title&sort_order=asc")

    assert response.status_code == 200

    returned_titles = [task["title"] for task in response.json()["items"]]

    assert returned_titles == sorted(titles)


def test_get_tasks_sort_by_title_descending(client):
    titles = ["Zebra task", "Alpha task", "Middle task"]

    for title in titles:
        client.post(
            "/api/v1/tasks",
            json={"title": title, "description": "Testing title sorting"},
        )

    response = client.get("/api/v1/tasks?sort_by=title&sort_order=desc")

    assert response.status_code == 200

    returned_titles = [task["title"] for task in response.json()["items"]]

    assert returned_titles == sorted(titles, reverse=True)


def test_get_tasks_sort_by_completed_ascending(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Completed task",
            "description": "Finished",
            "completed": True,
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Incomplete task",
            "description": "Pending",
            "completed": False,
        },
    )

    response = client.get("/api/v1/tasks?sort_by=completed&sort_order=asc")

    assert response.status_code == 200

    items = response.json()["items"]

    assert [task["completed"] for task in items] == [False, True]


def test_get_tasks_sort_by_completed_descending(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Incomplete task",
            "description": "Pending",
            "completed": False,
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Completed task",
            "description": "Finished",
            "completed": True,
        },
    )

    response = client.get("/api/v1/tasks?sort_by=completed&sort_order=desc")

    assert response.status_code == 200

    items = response.json()["items"]

    assert [task["completed"] for task in items] == [True, False]


def test_get_tasks_default_sorting_is_id_ascending(client):
    for number in range(3):
        client.post(
            "/api/v1/tasks",
            json={
                "title": f"Default sorting task {number}",
                "description": "Testing default sorting",
            },
        )

    response = client.get("/api/v1/tasks")

    assert response.status_code == 200

    items = response.json()["items"]
    task_ids = [task["id"] for task in items]

    assert task_ids == sorted(task_ids)


def test_get_tasks_sorting_with_filtering_and_search(client):
    client.post(
        "/api/v1/tasks",
        json={
            "title": "Zebra monitoring",
            "description": "Configure monitoring",
            "completed": False,
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Alpha monitoring",
            "description": "Configure monitoring",
            "completed": False,
        },
    )

    client.post(
        "/api/v1/tasks",
        json={
            "title": "Beta monitoring",
            "description": "Configure monitoring",
            "completed": True,
        },
    )

    response = client.get(
        "/api/v1/tasks?completed=false&search=monitoring&sort_by=title&sort_order=asc"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert [task["title"] for task in data["items"]] == [
        "Alpha monitoring",
        "Zebra monitoring",
    ]

    assert all(task["completed"] is False for task in data["items"])


def test_get_tasks_sorting_with_pagination(client):
    titles = [
        "Delta task",
        "Alpha task",
        "Echo task",
        "Bravo task",
        "Charlie task",
    ]

    for title in titles:
        client.post(
            "/api/v1/tasks",
            json={"title": title, "description": "Testing sorted pagination"},
        )

    response = client.get("/api/v1/tasks?sort_by=title&sort_order=asc&skip=1&limit=2")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 5
    assert data["skip"] == 1
    assert data["limit"] == 2
    assert [task["title"] for task in data["items"]] == [
        "Bravo task",
        "Charlie task",
    ]


def test_get_tasks_sorting_duplicate_titles_uses_id_as_secondary_sort(client):
    created_tasks = []

    for number in range(3):
        response = client.post(
            "/api/v1/tasks",
            json={
                "title": "Duplicate title",
                "description": f"Task number {number}",
            },
        )
        created_tasks.append(response.json())

    expected_ids = sorted(task["id"] for task in created_tasks)

    response = client.get("/api/v1/tasks?sort_by=title&sort_order=asc")

    assert response.status_code == 200

    returned_ids = [task["id"] for task in response.json()["items"]]

    assert returned_ids == expected_ids


def test_get_tasks_with_invalid_sort_by(client):
    response = client.get("/api/v1/tasks?sort_by=description")

    assert response.status_code == 422


def test_get_tasks_with_invalid_sort_order(client):
    response = client.get("/api/v1/tasks?sort_order=random")

    assert response.status_code == 422


# Existing task CRUD tests.


def test_get_task_by_id(client):
    create_response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Retrieve individual task",
            "description": "Testing GET task by ID",
        },
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = client.get(f"/api/v1/tasks/{task_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == "Retrieve individual task"
    assert data["description"] == "Testing GET task by ID"
    assert data["completed"] is False


def test_get_nonexistent_task_by_id(client):
    response = client.get("/api/v1/tasks/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_update_task(client):
    create_response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Original task",
            "description": "Original description",
        },
    )

    task_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/v1/tasks/{task_id}",
        json={
            "title": "Updated task",
            "description": "Updated description",
        },
    )

    assert update_response.status_code == 200

    data = update_response.json()

    assert data["title"] == "Updated task"
    assert data["description"] == "Updated description"
    assert data["completed"] is False


def test_delete_task(client):
    create_response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Task to delete",
            "description": "Testing task deletion",
        },
    )

    task_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/v1/tasks/{task_id}")

    assert delete_response.status_code == 204

    get_response = client.get("/api/v1/tasks")

    assert get_response.status_code == 200
    assert get_response.json()["items"] == []
    assert get_response.json()["total"] == 0


def test_get_nonexistent_task(client):
    response = client.put(
        "/api/v1/tasks/999999",
        json={
            "title": "Missing task",
            "description": "This task does not exist",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_create_task_with_invalid_title(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "AB",
            "description": "Title is too short",
        },
    )

    assert response.status_code == 422


def test_create_tasks_with_duplicate_titles(client):
    payload = {
        "title": "Duplicate title task",
        "description": "Testing duplicate titles",
    }

    first_response = client.post("/api/v1/tasks", json=payload)
    second_response = client.post("/api/v1/tasks", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    assert first_response.json()["id"] != second_response.json()["id"]


def test_delete_nonexistent_task(client):
    response = client.delete("/api/v1/tasks/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_create_task_with_empty_title(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "",
            "description": "Invalid empty title",
        },
    )

    assert response.status_code == 422


def test_create_task_with_title_too_long(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "A" * 101,
            "description": "Title exceeds maximum length",
        },
    )

    assert response.status_code == 422


def test_create_task_with_description_too_long(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Valid task title",
            "description": "A" * 501,
        },
    )

    assert response.status_code == 422


def test_create_completed_task(client):
    payload = {
        "title": "Configure monitoring",
        "description": "Configure application monitoring",
        "completed": True,
    }

    response = client.post("/api/v1/tasks", json=payload)

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == payload["title"]
    assert data["completed"] is True

    get_response = client.get("/api/v1/tasks")

    assert get_response.status_code == 200
    assert get_response.json()["items"][0]["completed"] is True


def test_update_task_completion_status(client):
    create_response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Deploy application",
            "description": "Deploy OpsBoard application",
        },
    )

    task_id = create_response.json()["id"]

    assert create_response.json()["completed"] is False

    complete_response = client.put(
        f"/api/v1/tasks/{task_id}",
        json={
            "title": "Deploy application",
            "description": "Deploy OpsBoard application",
            "completed": True,
        },
    )

    assert complete_response.status_code == 200
    assert complete_response.json()["completed"] is True

    incomplete_response = client.put(
        f"/api/v1/tasks/{task_id}",
        json={
            "title": "Deploy application",
            "description": "Deploy OpsBoard application",
            "completed": False,
        },
    )

    assert incomplete_response.status_code == 200
    assert incomplete_response.json()["completed"] is False
