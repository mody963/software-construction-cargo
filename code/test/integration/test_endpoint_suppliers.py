import pytest
import requests
from typing import Any


# zorg dat je zelf de juiste api key invult voor de werkende tests
# en mocht je een foute key willen hebben qua test let er dan op.
@pytest.fixture
def _data(test_api) -> dict[str, str]:
    return {
        "host": test_api,
        "api_path": "/api/v1/",
        "api_key": "f4a5c6i7l8i9t0y1m2a3n4a5g6",
    }


# GET

def test_get_suppliers_200(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers"
    response = requests.get(url, headers={'API_KEY': _data['api_key']})
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_suppliers_non_valid_key_401(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers"
    response = requests.get(url, headers={'API_KEY': 'ongeldige_key_123'})
    assert response.status_code == 401


def test_get_suppliers_no_api_key_401(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers"
    response = requests.get(url, headers={'API_KEY': ''})
    assert response.status_code == 401


# item/{id}
def test_get_supplier_by_id_200(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers/1"
    response = requests.get(url, headers={'API_KEY': _data['api_key']})
    assert response.status_code == 200
    assert response.json()["id"] == 1


# non exsistent id
def test_get_supplier_not_found_404(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers/999999999"
    response = requests.get(url, headers={'API_KEY': _data['api_key']})
    assert response.status_code == 404


# geen int gebruikt maar letters.
def test_get_supplier_invalid_id_400(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers/abc"
    response = requests.get(url, headers={'API_KEY': _data['api_key']})
    assert response.status_code == 400


# POST


def test_post_supplier_201(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers"
    json_body: dict[str, Any] = {
    "id": 999999,
    "code": "SUP-TEST-001",
    "name": "Test Supplier",
    "address": "Teststraat 10",
    "city": "Rotterdam",
    "zip_code": "3011 AA",
    "province": "Zuid-Holland",
    "country": "Netherlands",
    "contact_name": "Test Manager",
    "phone_number": "0612345678",
    "reference": "TEST001"
}
    response = requests.post(
        url, headers={'API_KEY': _data['api_key']}, json=json_body)
    assert response.status_code == 201, response.text


# Verkeerde types, strings waar int's en int's waar strings
def test_post_supplier_incorrect_types_400(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers"
    json_body: dict[str, Any] = {
        "id": "1",
        "code": "string",
        "name": "string",
        "address": "string",
        "city": "string",
        "zip_code": "string",
        "province": "string",
        "country": "string",
        "contact_name": "string",
        "phone_number": "string",
        "reference": "string"
    }
    response = requests.post(
        url, headers={'API_KEY': _data['api_key']}, json=json_body)
    assert response.status_code == 400


# PUT


def test_put_supplier_200(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers/1"
    json_body: dict[str, Any] = {
        "id": 10,
        "code": "test",
        "name": "test",
        "address": "test",
        "city": "test",
        "zip_code": "test",
        "province": "test",
        "country": "test",
        "contact_name": "test",
        "phone_number": "test",
        "reference": "test"
    }
    response = requests.put(
        url, headers={'API_KEY': _data['api_key']}, json=json_body)
    assert response.status_code == 200


def test_put_supplier_wrong_key_403(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}suppliers/1"
    json_body: dict[str, Any] = {
        "id": 10,
        "code": "test",
        "name": "test",
        "address": "test",
        "city": "test",
        "zip_code": "test",
        "province": "test",
        "country": "test",
        "contact_name": "test",
        "phone_number": "test",
        "reference": "test"
    }
    response = requests.put(
        url, headers={'API_KEY': "d4s2a0b0a1n4a0l0y7t"}, json=json_body)
    assert response.status_code == 403
