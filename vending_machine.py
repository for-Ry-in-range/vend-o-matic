import json
from http.server import BaseHTTPRequestHandler, HTTPServer


PRICE = 2
INITIAL_STOCK = 5
NUM_ITEMS = 3

state = {
    "coins": 0,
    "inventory": [INITIAL_STOCK] * NUM_ITEMS,
}


class VendingMachineHandler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        """
        Remove default excess logging
        """
        pass

    def _respond(self, code, headers=None, body=None):
        """
        Helper function for sending HTTP response
        """
        self.send_response(code)
        if headers:
            for k, v in headers.items():
                self.send_header(k, v)
        if body is not None:
            encoded = json.dumps(body).encode()
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", len(encoded))
            self.end_headers()
            self.wfile.write(encoded)
        else:
            self.end_headers()

    def _read_body(self):
        """
        Helper function for parsing from JSON to Python dict
        """
        length = int(self.headers.get("Content-Length", 0))
        if length:
            return json.loads(self.rfile.read(length))
        else: 
            return {}

    def _item_id(self):
        """
        Helper function for extracting item ID from URL
        """
        parts = self.path.split("/")
        if len(parts) == 3 and parts[1] == "inventory" and parts[2].isdigit():
            i = int(parts[2])
            if 0 <= i < NUM_ITEMS:
                return i
        return None

    def do_PUT(self):
        """
        Adding a coin or purchasing a beverage
        """
        
        # Add a coin
        if self.path == "/":
            body = self._read_body()
            if body.get("coin") == 1:
                state["coins"] += 1
            self._respond(204, {"X-Coins": state["coins"]})

        # Attempt to purchase
        elif self.path.startswith("/inventory/"):
            item_id = self._item_id()
            if item_id is None:
                self._respond(404, {"X-Coins": state["coins"]})
                return
            if state["coins"] < PRICE:
                self._respond(403, {"X-Coins": state["coins"]})
                return
            if state["inventory"][item_id] == 0:
                self._respond(404, {"X-Coins": state["coins"]})
                return
            state["inventory"][item_id] -= 1
            change = state["coins"] - PRICE
            state["coins"] = 0
            self._respond(
                200,
                {
                    "X-Coins": change,
                    "X-Inventory-Remaining": state["inventory"][item_id],
                },
                {"quantity": 1},
            )
        else:
            self._respond(404)

    def do_DELETE(self):
        """
        Cancel a transaction and return coins
        """
        if self.path == "/":
            coins = state["coins"]
            state["coins"] = 0
            self._respond(204, {"X-Coins": coins})
        else:
            self._respond(404)

    def do_GET(self):
        """
        Check inventory of one item or all items
        """
        if self.path == "/inventory":
            self._respond(200, body=state["inventory"])
        elif self.path.startswith("/inventory/"):
            item_id = self._item_id()
            if item_id is None:
                self._respond(404)
                return
            self._respond(200, body=state["inventory"][item_id])
        else:
            self._respond(404)


if __name__ == "__main__":
    port = 8080
    server = HTTPServer(("0.0.0.0", port), VendingMachineHandler)
    print(f"Vending machine is running on http://localhost:{port}")
    server.serve_forever()
