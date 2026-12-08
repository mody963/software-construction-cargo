import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_api_is_running():
    response = client.get("/")

    assert response.status_code == 200


def test_get_suppliers_empty(client):
    response = client.get("/api/v2/suppliers")

    assert response.status_code == 200
    assert response.json() == []


@pytest.fixture
def supplier_data():
    return {
        "code": "SP001",
        "name": "Test Supplier",
        "address": "Teststraat 10",
        "city": "Rotterdam",
        "zip_code": "3011 AA",
        "province": "Zuid-Holland",
        "country": "Netherlands",
        "contact_name": "Test Manager",
        "phone_number": "0612345678",
        "reference": "Test Company"
    }


@pytest.fixture
# fixture die automatisch een supplier aanmaakt voor tests waarbij al een supplier moet bestaan.
def created_supplier(client, supplier_data):
    response = client.post(
        "/api/v2/suppliers",
        json=supplier_data
    )

    assert response.status_code == 201

    return response.json()


def test_get_suppliers(client, created_supplier):
    response = client.get("/api/v2/suppliers")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == created_supplier["id"]


def test_get_supplier_by_id(client, created_supplier):
    supplier_id = created_supplier["id"]

    response = client.get(f"/api/v2/suppliers/{supplier_id}")

    assert response.status_code == 200
    assert response.json() == created_supplier


def test_get_nonexistent_supplier(client):
    response = client.get("/api/v2/suppliers/999999")

    assert response.status_code == 404


def test_get_invalid_supplier_id(client):
    response = client.get("/api/v2/suppliers/abc")

    assert response.status_code == 422


def test_create_supplier(client, supplier_data):
    response = client.post(
        "/api/v2/suppliers",
        json=supplier_data
    )

    assert response.status_code == 201

    supplier = response.json()

    assert supplier["code"] == supplier_data["code"]
    assert supplier["name"] == supplier_data["name"]
    assert "id" in supplier
    assert "created_at" in supplier
    assert "updated_at" in supplier

    get_response = client.get(
        f"/api/v2/suppliers/{supplier['id']}"
    )

    assert get_response.status_code == 200
    assert get_response.json() == supplier


def test_create_duplicate_supplier(
    client, supplier_data, created_supplier
):
    response = client.post(
        "/api/v2/suppliers",
        json=supplier_data
    )

    assert response.status_code == 409

    get_response = client.get("/api/v2/suppliers")

    assert len(get_response.json()) == 1


def test_create_supplier_missing_field(client, supplier_data):
    del supplier_data["name"]

    response = client.post(
        "/api/v2/suppliers",
        json=supplier_data
    )

    assert response.status_code == 422


def test_update_supplier(client, supplier_data, created_supplier):
    supplier_id = created_supplier["id"]

    supplier_data["name"] = "Updated Supplier"
    supplier_data["address"] = "Teststraat 20"

    response = client.put(
        f"/api/v2/suppliers/{supplier_id}",
        json=supplier_data
    )

    assert response.status_code == 200

    updated = response.json()

    assert updated["name"] == "Updated Supplier"
    assert updated["address"] == "Teststraat 20"
    assert updated["id"] == supplier_id
    assert updated["created_at"] == created_supplier["created_at"]
    assert updated["updated_at"] > created_supplier["updated_at"]

    get_response = client.get(
        f"/api/v2/suppliers/{supplier_id}"
    )

    assert get_response.status_code == 200
    assert get_response.json() == updated


def test_update_nonexistent_supplier(client, supplier_data):
    response = client.put(
        "/api/v2/suppliers/999999",
        json=supplier_data
    )

    assert response.status_code == 404


def test_update_duplicate_code(
    client, supplier_data, created_supplier
):
    supplier_data["code"] = "SP002"

    response = client.post(
        "/api/v2/suppliers",
        json=supplier_data
    )

    assert response.status_code == 201

    second_supplier = response.json()

    supplier_data["code"] = created_supplier["code"]

    response = client.put(
        f"/api/v2/suppliers/{second_supplier['id']}",
        json=supplier_data
    )

    assert response.status_code == 409

    get_response = client.get(
        f"/api/v2/suppliers/{second_supplier['id']}"
    )

    assert get_response.status_code == 200
    assert get_response.json()["code"] == "SP002"


def test_delete_supplier(client, created_supplier):
    supplier_id = created_supplier["id"]

    response = client.delete(
        f"/api/v2/suppliers/{supplier_id}"
    )

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(
        f"/api/v2/suppliers/{supplier_id}"
    )

    assert get_response.status_code == 404


def test_delete_nonexistent_supplier(client):
    response = client.delete("/api/v2/suppliers/999999")

    assert response.status_code == 404


def test_delete_suppliers_wrong_method(client):
    response = client.delete("/api/v2/suppliers")

    assert response.status_code == 405
