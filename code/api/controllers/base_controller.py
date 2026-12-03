import json
from helpers import validator

from enums_.resource import Resource


class BaseController:
    GET_FUNCTIONS = {}
    POST_FUNCTIONS = {}
    PUT_FUNCTIONS = {}
    DELETE_FUNCTIONS = {}
     # de rest alleen nog un resources toevoegen. maar dit is om de issues appart te houden 
    # voor nu dus issue 26, 27, 32, 33, 35, 36 gedaan zodat we die appart houden bij de issues fixen en er niet nog meer bij komen te staan. 

    @classmethod
    def dispatch_request(cls, request_handler, method: str, paths: list[str]):
        method = method.upper()
        if method not in {"GET", "POST", "PUT", "DELETE"}:
            return 405, None

        functions = getattr(cls, f"{method}_FUNCTIONS", {})
        selected_function = None
        for route, function in functions.items():
            if isinstance(route, str):
                route = (route, "id") if method == "DELETE" else (route,)
            if len(route) != len(paths):
                continue
            if all(expected == actual or expected == "id" for expected, actual in zip(route, paths)):
                selected_function = function
                break

        if selected_function is None:
            return (405, None) if method == "DELETE" and len(paths) == 1 else (404, None)

        resource_id = None
        if len(paths) > 1:
            try:
                resource_id = int(paths[1])

                # FIX: Validate resource ID
                if resource_id < 0:
                    return 400, {"error": "ID must be greater than zero"}

            except ValueError:
                return 400, {"error": "ID must be an integer"}

        if method == "GET":
            result = selected_function(resource_id)
            return (404, None) if result is None else (200, result)

        if method in {"POST", "PUT"}:
            try:
                payload = request_handler.read_json_body()
            except (json.JSONDecodeError, UnicodeDecodeError):
                return 400, {"error": "Invalid JSON format"}

            resource = paths[0]

            if method == "POST" or len(paths) == 2:
                is_valid, error_message = validator.validate_request_body(
                    resource, payload
                )

                if not is_valid:
                    return 400, {"error": error_message}

            if method == "POST":
                try:
                    selected_function(payload)
                    return 201, None

                except ValueError as error:

                    if resource == Resource.ITEMS:
                        if str(error) in {
                            "Item line does not exist.",
                            "Item group does not exist.",
                            "Item type does not exist.",
                            "Supplier does not exist.",
                            "Item code already exists."
                        }:
                            return 400, {"error": str(error)}

                    # Duplicate ID validation
                    if str(error) == "An item with this key already exists.":
                        if resource == Resource.ORDERS:
                            return 409, {"error": str(error)}

                        return 400, {"error": str(error)}

                    if resource == Resource.ORDERS:
                        if str(error) in {
                            "Order item amount must be greater than zero.",
                            "Insufficient stock for order item.",
                            "Duplicate item in order.",
                            "Order item does not exist.",
                            "Order client does not exist."
                        }:
                            return 400, {"error": str(error)}

                    raise
            if len(paths) == 2:
                get_function = cls.GET_FUNCTIONS.get((resource, "id"))
                if get_function is not None and get_function(resource_id) is None:
                    return 404, None
            

            # PUT
            try:
                selected_function(resource_id, payload)
                return 200, None

            except ValueError as error:

                if resource == Resource.ITEMS:
                    if str(error) in {
                        "Item line does not exist.",
                        "Item group does not exist.",
                        "Item type does not exist.",
                        "Supplier does not exist.",
                        "Item code already exists."
                    }:
                        return 400, {"error": str(error)}
                if (
                    resource == Resource.ORDERS
                    and str(error) == "Order does not exist."
                ):
                    return 404, {"error": str(error)}

                raise

        # DELETE
        selected_function(resource_id)
        return 200, None
