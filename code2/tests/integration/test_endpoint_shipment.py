import pytest


@pytest.fixture
def shipment_data():
    return {
        "reference": "SHP-TEST-001",
        "order_id": 1,
        "shipment_date": "2025-03-05T18:51:53Z",
        "shipment_type": "Outgoing",
        "shipment_status": "Scheduled",
        "carrier_name": "PostNL",
        "shipping_method": "Standard",
        "payment_type": "Automated"
    }

@pytest.fixture
def created_shipment(client, shipment_data):
    response = client.post(
        "/api/v2/shipments",
        json=shipment_data
    )

    assert response.status_code == 201

    return response.json()

    # Deze fixture maakt automatisch een shipment aan voor tests waarbij er al eentje moet bestaan.


@pytest.fixture
def created_shipment_with_items(client, created_shipment):
    shipment_id = created_shipment["id"]

    response = client.put(
        f"/api/v2/shipments/{shipment_id}/items",
        json={
            "items": [
                {"item_id": 12, "amount": 100},
                {"item_id": 25, "amount": 50}
            ]
        }
    )

    assert response.status_code == 200

    return response.json()

    # We hergebruiken de created_shipment fixture en voegen hier items aan toe.


