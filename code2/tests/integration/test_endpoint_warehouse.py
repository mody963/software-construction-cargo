from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_api_is_running():
    response = client.get("/")

    assert response.status_code == 200

def test_get_warehouses_empty(client):
    response = client.get("/api/v2/warehouses")

    assert response.status_code == 200
    assert response.json() == []

import pytest


@pytest.fixture
def warehouse_data():
    return {
        "code": "WH001",
        "name": "Test Warehouse",
        "address": "Teststraat 10",
        "city": "Rotterdam",
        "zip_code": "3011 AA",
        "province": "Zuid-Holland",
        "country": "Netherlands",
        "contact_name": "Test Manager",
        "contact_phone": "0612345678",
        "contact_email": "test@example.com"
    }

@pytest.fixture 
def created_warehouse(client, warehouse_data): # fixture die automatisch een warehouse aanmaakt voor tests waarbij al een warehouse moet bestaan.
    response = client.post(
        "/api/v2/warehouses",
        json=warehouse_data
    )

    assert response.status_code == 201

    return response.json()

def test_get_warehouses(client, created_warehouse):
    response = client.get("/api/v2/warehouses")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == created_warehouse["id"]

def test_get_warehouse_by_id(client, created_warehouse):
    warehouse_id = created_warehouse["id"]

    response = client.get(f"/api/v2/warehouses/{warehouse_id}")

    assert response.status_code == 200
    assert response.json() == created_warehouse

def test_get_nonexistent_warehouse(client):
    response = client.get("/api/v2/warehouses/999999")

    assert response.status_code == 404

def test_get_invalid_warehouse_id(client):
    response = client.get("/api/v2/warehouses/abc")

    assert response.status_code == 422

def test_create_warehouse(client, warehouse_data):
    response = client.post(
        "/api/v2/warehouses",
        json=warehouse_data
    )

    assert response.status_code == 201

    warehouse = response.json()

    assert warehouse["code"] == warehouse_data["code"]
    assert warehouse["name"] == warehouse_data["name"]
    assert "id" in warehouse
    assert "created_at" in warehouse
    assert "updated_at" in warehouse

    get_response = client.get(
        f"/api/v2/warehouses/{warehouse['id']}"
    )

    assert get_response.status_code == 200
    assert get_response.json() == warehouse

def test_create_duplicate_warehouse(
    client, warehouse_data, created_warehouse
):
    response = client.post(
        "/api/v2/warehouses",
        json=warehouse_data
    )

    assert response.status_code == 409

    get_response = client.get("/api/v2/warehouses")

    assert len(get_response.json()) == 1

def test_create_warehouse_missing_field(client, warehouse_data):
    del warehouse_data["name"]

    response = client.post(
        "/api/v2/warehouses",
        json=warehouse_data
    )

    assert response.status_code == 422

def test_update_warehouse(client, warehouse_data, created_warehouse):
    warehouse_id = created_warehouse["id"]

    warehouse_data["name"] = "Updated Warehouse"
    warehouse_data["address"] = "Teststraat 20"

    response = client.put(
        f"/api/v2/warehouses/{warehouse_id}",
        json=warehouse_data
    )

    assert response.status_code == 200

    updated = response.json()

    assert updated["name"] == "Updated Warehouse"
    assert updated["address"] == "Teststraat 20"
    assert updated["id"] == warehouse_id
    assert updated["created_at"] == created_warehouse["created_at"]
    assert updated["updated_at"] > created_warehouse["updated_at"]

    get_response = client.get(
        f"/api/v2/warehouses/{warehouse_id}"
    )

    assert get_response.status_code == 200
    assert get_response.json() == updated

def test_update_nonexistent_warehouse(client, warehouse_data):
    response = client.put(
        "/api/v2/warehouses/999999",
        json=warehouse_data
    )

    assert response.status_code == 404

def test_update_duplicate_code(
    client, warehouse_data, created_warehouse
):
    warehouse_data["code"] = "WH002"

    response = client.post(
        "/api/v2/warehouses",
        json=warehouse_data
    )

    assert response.status_code == 201

    second_warehouse = response.json()

    warehouse_data["code"] = created_warehouse["code"]

    response = client.put(
        f"/api/v2/warehouses/{second_warehouse['id']}",
        json=warehouse_data
    )

    assert response.status_code == 409

    get_response = client.get(
        f"/api/v2/warehouses/{second_warehouse['id']}"
    )

    assert get_response.status_code == 200
    assert get_response.json()["code"] == "WH002"

def test_delete_warehouse(client, created_warehouse):
    warehouse_id = created_warehouse["id"]

    response = client.delete(
        f"/api/v2/warehouses/{warehouse_id}"
    )

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(
        f"/api/v2/warehouses/{warehouse_id}"
    )

    assert get_response.status_code == 404

def test_delete_nonexistent_warehouse(client):
    response = client.delete("/api/v2/warehouses/999999")

    assert response.status_code == 404

def test_delete_warehouses_wrong_method(client):
    response = client.delete("/api/v2/warehouses")

    assert response.status_code == 405