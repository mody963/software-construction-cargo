import pytest


@pytest.fixture
def item_type_data():
    return {
        "name": "Test Item_type",
        "description": "Test Description",
    }


@pytest.fixture
def created_item_type(item_type, item_type_data):
    response = item_type.post("/api/v2/item_types", json=item_type_data)

    assert response.status_code == 201

    return response.json()


def test_get_item_type_empty(item_type):
    response = item_type.get("/api/v2/item_types")

    assert response.status_code == 200
    assert response.json() == []


def test_get_item_type(item_type, created_item_type):
    response = item_type.get("/api/v2/item_types")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == created_item_type["id"]


def test_get_item_type_by_id(item_type, created_item_type):
    item_type_id = created_item_type["id"]

    response = item_type.get(f"/api/v2/item_types/{item_type_id}")

    assert response.status_code == 200
    assert response.json() == created_item_type


def test_get_nonexistent_item_type(item_type):
    response = item_type.get("/api/v2/item_types/999999")

    assert response.status_code == 404


def test_get_invalid_item_type_id(item_type):
    response = item_type.get("/api/v2/item_types/abc")

    assert response.status_code == 422


def test_create_item_type(item_type, item_type_data):
    response = item_type.post("/api/v2/item_types", json=item_type_data)

    assert response.status_code == 201

    created = response.json()

    assert created["name"] == item_type_data["name"]
    assert "id" in created
    assert "created_at" in created
    assert "updated_at" in created

    get_response = item_type.get(f"/api/v2/item_types/{created['id']}")

    assert get_response.status_code == 200
    assert get_response.json() == created


def test_create_item_type_missing_field(item_type, item_type_data):
    del item_type_data["name"]

    response = item_type.post("/api/v2/item_types", json=item_type_data)

    assert response.status_code == 422


def test_update_item_type(item_type, item_type_data, created_item_type):
    item_type_id = created_item_type["id"]

    item_type_data["name"] = "Updated Item_type"
    item_type_data["address"] = "Test description 2"

    response = item_type.put(
        f"/api/v2/item_types/{item_type_id}", json=item_type_data)

    assert response.status_code == 200

    updated = response.json()

    assert updated["name"] == "Updated Item_type"
    assert updated["address"] == "Test description 2"
    assert updated["id"] == item_type_id
    assert updated["created_at"] == created_item_type["created_at"]
    assert updated["updated_at"] > created_item_type["updated_at"]

    get_response = item_type.get(f"/api/v2/item_types/{item_type_id}")

    assert get_response.status_code == 200
    assert get_response.json() == updated


def test_update_nonexistent_item_type(item_type, item_type_data):
    response = item_type.put("/api/v2/item_types/999999", json=item_type_data)

    assert response.status_code == 404


def test_delete_item_type(item_type, created_item_type):
    item_type_id = created_item_type["id"]

    response = item_type.delete(f"/api/v2/item_types/{item_type_id}")

    assert response.status_code == 204
    assert response.content == b""

    get_response = item_type.get(f"/api/v2/item_types/{item_type_id}")

    assert get_response.status_code == 404


def test_delete_nonexistent_item_type(item_type):
    response = item_type.delete("/api/v2/item_types/999999")

    assert response.status_code == 404


def test_delete_item_type_wrong_method(item_type):
    response = item_type.delete("/api/v2/item_types")

    assert response.status_code == 405
