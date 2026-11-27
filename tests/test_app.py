import pytest
from app import create_app

@pytest.fixture
def client(tmp_path):
    app = create_app(tmp_path / "test.db")
    app.config["TESTING"] = True
    return app.test_client()

def test_home(client):
    assert client.get("/").status_code == 200

def test_empty_tasks(client):
    assert client.get("/api/tasks").json == []

def test_create(client):
    response = client.post("/api/tasks", json={"title":"Learn Python"})
    assert response.status_code == 201
    assert len(client.get("/api/tasks").json) == 1

def test_validation(client):
    assert client.post("/api/tasks", json={"title":""}).status_code == 400

def test_update(client):
    task = client.post("/api/tasks", json={"title":"Write tests"}).json
    response = client.patch(f"/api/tasks/{task['id']}", json={"status":"done"})
    assert response.status_code == 200
    assert client.get("/api/tasks").json[0]["status"] == "done"

def test_delete(client):
    task = client.post("/api/tasks", json={"title":"Temporary"}).json
    assert client.delete(f"/api/tasks/{task['id']}").status_code == 200
    assert client.get("/api/tasks").json == []

def test_not_found(client):
    assert client.delete("/api/tasks/999").status_code == 404

def test_invalid_priority(client):
    response = client.post("/api/tasks", json={"title":"Test","priority":"invalid"})
    assert response.status_code == 400
