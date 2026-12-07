import pytest


@pytest.fixture
def client_data():
    return {
        "name": "Test Client",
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
def created_client(client, client_data):
    response = client.post( "/api/v2/clients", json=client_data)

    assert response.status_code == 201

    return response.json()


def test_get_clients_empty(client):
    response = client.get("/api/v2/clients")

    assert response.status_code == 200
    assert response.json() == []


def test_get_clients(client, created_client):
    response = client.get("/api/v2/clients")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == created_client["id"]


def test_get_client_by_id(client, created_client):
    client_id = created_client["id"]

    response = client.get(f"/api/v2/clients/{client_id}")

    assert response.status_code == 200
    assert response.json() == created_client


def test_get_nonexistent_client(client):
    response = client.get("/api/v2/clients/999999")

    assert response.status_code == 404


def test_get_invalid_client_id(client):
    response = client.get("/api/v2/clients/abc")

    assert response.status_code == 422


def test_create_client(client, client_data):
    response = client.post( "/api/v2/clients",json=client_data)

    assert response.status_code == 201

    created = response.json()

    assert created["name"] == client_data["name"]
    assert "id" in created
    assert "created_at" in created
    assert "updated_at" in created

    get_response = client.get(f"/api/v2/clients/{created['id']}")

    assert get_response.status_code == 200
    assert get_response.json() == created


def test_create_client_missing_field(client, client_data):
    del client_data["name"]

    response = client.post("/api/v2/clients", json=client_data)

    assert response.status_code == 422


def test_update_client(client, client_data, created_client):
    client_id = created_client["id"]

    client_data["name"] = "Updated Client"
    client_data["address"] = "Teststraat 20"

    response = client.put(f"/api/v2/clients/{client_id}",json=client_data)

    assert response.status_code == 200

    updated = response.json()

    assert updated["name"] == "Updated Client"
    assert updated["address"] == "Teststraat 20"
    assert updated["id"] == client_id
    assert updated["created_at"] == created_client["created_at"]
    assert updated["updated_at"] > created_client["updated_at"]

    get_response = client.get( f"/api/v2/clients/{client_id}" )

    assert get_response.status_code == 200
    assert get_response.json() == updated


def test_update_nonexistent_client(client, client_data):
    response = client.put("/api/v2/clients/999999",json=client_data)

    assert response.status_code == 404


def test_delete_client(client, created_client):
    client_id = created_client["id"]

    response = client.delete( f"/api/v2/clients/{client_id}" )

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(f"/api/v2/clients/{client_id}")

    assert get_response.status_code == 404


def test_delete_nonexistent_client(client):
    response = client.delete("/api/v2/clients/999999")

    assert response.status_code == 404


def test_delete_clients_wrong_method(client):
    response = client.delete("/api/v2/clients")

    assert response.status_code == 405