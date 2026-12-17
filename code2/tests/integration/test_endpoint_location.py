import pytest


BASE_URL = "/api/v2/locations"
WAREHOUSE_URL = "/api/v2/warehouses"


@pytest.fixture
def warehouse_id(client):
    response = client.post(WAREHOUSE_URL, json={
        "code": "LOC-TEST-WH",
        "name": "Test Warehouse",
        "address": "Teststraat 10",
        "city": "Rotterdam",
        "zip_code": "3011 AA",
        "province": "Zuid-Holland",
        "country": "Netherlands",
        "contact_name": "Test Manager",
        "contact_phone": "0612345678",
        "contact_email": "manager@example.com"
    })

    assert response.status_code == 201
    return response.json()["id"]


@pytest.fixture
def location_data(warehouse_id):
    return {
        "warehouse_id": warehouse_id,
        "code": "LOC-001",
        "name": "Test Location"
    }


def test_location_crud(client, location_data):
    # Create
    response = client.post(BASE_URL, json=location_data)
    assert response.status_code == 201

    location_id = response.json()["id"]

    # Read all
    response = client.get(BASE_URL)
    assert response.status_code == 200
    assert any(location["id"] == location_id
               for location in response.json())

    # Read by ID
    response = client.get(f"{BASE_URL}/{location_id}")
    assert response.status_code == 200
    assert response.json()["code"] == location_data["code"]

    # Update
    location_data["name"] = "Updated Location"

    response = client.put(
        f"{BASE_URL}/{location_id}",
        json=location_data
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Location"

    # Delete
    response = client.delete(f"{BASE_URL}/{location_id}")
    assert response.status_code == 204

    # Verify deletion
    response = client.get(f"{BASE_URL}/{location_id}")
    assert response.status_code == 404


def test_create_duplicate_location(client, location_data):
    response = client.post(BASE_URL, json=location_data)
    assert response.status_code == 201

    response = client.post(BASE_URL, json=location_data)
    assert response.status_code == 409


def test_create_location_invalid_warehouse(client, location_data):
    location_data["warehouse_id"] = 999999

    response = client.post(BASE_URL, json=location_data)
    assert response.status_code == 404


def test_create_location_missing_field(client, location_data):
    del location_data["code"]

    response = client.post(BASE_URL, json=location_data)
    assert response.status_code == 422


def test_get_warehouse_locations(client, location_data, warehouse_id):
    response = client.post(BASE_URL, json=location_data)
    assert response.status_code == 201

    location_id = response.json()["id"]

    response = client.get(
        f"{WAREHOUSE_URL}/{warehouse_id}/locations"
    )

    assert response.status_code == 200

    locations = response.json()

    assert any(location["id"] == location_id for location in locations)
    assert all(location["warehouse_id"] == warehouse_id
               for location in locations)


def test_delete_warehouse_with_locations(
    client, location_data, warehouse_id
):
    response = client.post(BASE_URL, json=location_data)
    assert response.status_code == 201

    response = client.delete(f"{WAREHOUSE_URL}/{warehouse_id}")
    assert response.status_code == 409

    response = client.get(f"{WAREHOUSE_URL}/{warehouse_id}")
    assert response.status_code == 200