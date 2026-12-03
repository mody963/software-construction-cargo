from Logic.GenericRepository import GenericRepository
from models.order import Order
from providers import data_provider

ORDERS = []

class Orders(GenericRepository[Order]):
    def __init__(self, root_path, is_debug=False):
        super().__init__(
            file_path=root_path + "order.json",
            model=Order,
            key_fields=("id",),
            debug=is_debug
        )

    def get_orders(self):
        result = []
        for x in self.get_all():
            result.append(self._with_items(x))
        return result

    def get_order(self, order_id):
        order = self.get_by_id(order_id)
        if order is not None:
            return self._with_items(order)
        return None

    def get_items_in_order(self, order_id):
        rows = data_provider.fetch_order_item_pool().get_items_for_order(order_id)
        return [{"item_id": r["item_id"], "amount": r["amount"]} for r in rows]

    def get_orders_for_client(self, client_id):
        result = []
        for x in self.data:
            if (x.client_id == client_id
                    or x.ship_to_client_id == client_id
                    or x.bill_to_client_id == client_id):
                result.append(self._with_items(x))
        return result

    def validate_order_items(self, items):
        item_pool = data_provider.fetch_item_pool()
        seen_items = set()

        for item in items:
            item_id = item["item_id"]

            if item_id in seen_items:
                raise ValueError("Duplicate item in order.")

            if item_pool.get_item(item_id) is None:
                raise ValueError("Order item does not exist.")

            seen_items.add(item_id)

    def validate_order_clients(self, order):
        client_pool = data_provider.fetch_client_pool()

        for field in (
            "client_id",
            "ship_to_client_id",
            "bill_to_client_id"
        ):
            if client_pool.get_client(order[field]) is None:
                raise ValueError("Order client does not exist.")

    #  je controleert noh  iet of de hoeveelheid beschikbare vooraad aanwezig is bij de add order. hiervoor ud s een nieuwe fucntie toe laten voegen. 
    def validate_order_stock(self, items):
        inventory_pool = data_provider.fetch_inventory_pool()

        for item in items:
            item_id = item["item_id"]
            amount = item["amount"]

            if amount <= 0:
                raise ValueError(
                    "Order item amount must be greater than zero."
                )

            inventory_totals = (
                inventory_pool.get_inventory_totals_for_item(item_id)
            )

            available_stock = inventory_totals["total_available"]

            if amount > available_stock:
                raise ValueError(
                    "Insufficient stock for order item."
                )

    def add_order(self, order):
        items = order.pop("items", [])

        self.validate_order_clients(order)
        self.validate_order_items(items)
        self.validate_order_stock(items)

        order["created_at"] = self.get_timestamp()
        order["updated_at"] = self.get_timestamp()

        new_order = Order(**order)
        self.insert(new_order)

        data_provider.fetch_order_item_pool().set_items_for_order(
            order["id"], items
        )

    def update_order(self, order_id, order):
        items = order.pop("items", None)
        existing_order = self.get_by_id(order_id)

        if existing_order is None: 
            raise ValueError("Order does not exist.")

        order["id"] = order_id
        order["created_at"] = existing_order.created_at
        order["updated_at"] = self.get_timestamp()

        updated_order = Order(**order)
        self.update(order_id, item=updated_order)

        if items is not None:
            self.update_items_in_order(order_id, items)


    def update_items_in_order(self, order_id, items):
        current = self.get_items_in_order(order_id)
        current_by_item = {x["item_id"]: x["amount"] for x in current}
        new_by_item = {x["item_id"]: x["amount"] for x in items}

        inventory_pool = data_provider.fetch_inventory_pool()
        for item_id, new_amount in new_by_item.items():
            old_amount = current_by_item.get(item_id, 0)
            delta = new_amount - old_amount
            if delta != 0:
                self._apply_allocation_delta(inventory_pool, item_id, delta)
        for item_id, old_amount in current_by_item.items():
            if item_id not in new_by_item:
                self._apply_allocation_delta(inventory_pool, item_id, -old_amount)

        data_provider.fetch_order_item_pool().set_items_for_order(order_id, items)

    @staticmethod
    def _apply_allocation_delta(inventory_pool, item_id, delta):
        inventories = inventory_pool.get_inventories_for_item(item_id)
        if not inventories:
            return
        target = max(inventories, key=lambda z: z["quantity_on_hand"])
        target["quantity_allocated"] = max(0, target["quantity_allocated"] + delta)
        inventory_pool.update_inventory(item_id, target["location_id"], target)

    def remove_order(self, order_id):
        self.delete(order_id)
        data_provider.fetch_order_item_pool().remove_items_for_order(order_id)

    def _with_items(self, order):
        order = vars(order).copy()
        order["items"] = self.get_items_in_order(order["id"])
        return order
