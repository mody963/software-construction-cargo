from enum import StrEnum


class Resource(StrEnum):
    CLIENTS = "clients"
    ORDERS = "orders"
    SHIPMENTS = "shipments"
    WAREHOUSES = "warehouses"
    LOCATIONS = "locations"
    TRANSFERS = "transfers"
    ITEMS = "items"
    ITEM_GROUPS = "item_groups"
    ITEM_LINES = "item_lines"
    ITEM_TYPES = "item_types"
    INVENTORIES = "inventories"
    SUPPLIERS = "suppliers"