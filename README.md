# Vend-O-Matic

An HTTP vending machine program.

## Requirements

- Python 3

## Setup

Clone the project and then `cd` into the project directory.

## Running the program

```bash
python3 vending_machine.py
```

The server will run on `http://localhost:8080`.

## Endpoints


Insert a coin:
```bash
curl -i -X PUT http://localhost:8080/ \
  -H "Content-Type: application/json" \
  -d '{"coin":1}'
```

Return all coins:
```bash
curl -i -X DELETE http://localhost:8080/
```

Get the inventory of the whole vending machine:
```bash
curl http://localhost:8080/inventory
```

Get a specific beverage's quantity:
```bash
curl http://localhost:8080/inventory/0
```

Purchase a beverage:
```bash
curl -i -X PUT http://localhost:8080/inventory/0
```

## Notes

- The three beverage IDs are 0, 1, and 2
- Price is 2 coins per beverage
- The inventory resets when the server is restarted