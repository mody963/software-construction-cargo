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
        "api_key": "r2e4c6e8i0v3i5n7g9s",
    }


# GET

# item_types
def test_get_inventories_200(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}inventories"
    response = requests.get(url, headers={'API_KEY': _data['api_key']})
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_inventories_non_valid_key_401(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}inventories"
    response = requests.get(url, headers={'API_KEY': 'ongeldige_key_123'})
    assert response.status_code == 401


def test_get_inventories_no_api_key_401(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}inventories"
    response = requests.get(url, headers={'API_KEY': ''})
    assert response.status_code == 401

# POST


def test_post_inventory_201(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}inventories"
    json_body: dict[str, Any] = {
        "item_id": 0,
        "location_id": 0,
        "quantity_on_hand": 0,
        "quantity_expected": 0,
        "quantity_ordered": 0,
        "quantity_allocated": 0,
    }
    response = requests.post(
        url, headers={'API_KEY': _data['api_key']}, json=json_body)
    assert response.status_code == 201


# Verkeerde types, strings waar int's en int's waar strings
def test_post_inventory_incorrect_400(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}inventories"
    json_body: dict[str, Any] = {
        "item_id": "0",
        "location_id": "0",
        "quantity_on_hand": 0,
        "quantity_expected": 0,
        "quantity_ordered": 0,
        "quantity_allocated": 0,
    }
    response = requests.post(
        url, headers={'API_KEY': _data['api_key']}, json=json_body)
    assert response.status_code == 400


def test_post_inventory_wrong_key_403(_data: dict[str, str]):
    url: str = f"http://{_data['host']}{_data['api_path']}inventories"
    json_body: dict[str, Any] = {
        "item_id": "0",
        "location_id": "0",
        "quantity_on_hand": 0,
        "quantity_expected": 0,
        "quantity_ordered": 0,
        "quantity_allocated": 0,
    }
    response = requests.post(
        url, headers={'API_KEY': "d4s2a0b0a1n4a0l0y7t"}, json=json_body)

    # Deze key heeft geen POST rechten op warehouses
    assert response.status_code == 403
