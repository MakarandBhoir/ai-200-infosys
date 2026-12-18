import json
import os
from azure.servicebus import ServiceBusClient, ServiceBusMessage

# Set these as environment variables, or replace the defaults below
CONNECTION_STR = os.getenv("SERVICEBUS_CONNECTION_STR", "Key")
QUEUE_NAME = os.getenv("SERVICEBUS_QUEUE_NAME", "orders")

orders = [
    {"orderId": "ORD-1001", "productId": "101", "name": "Surface Laptop 6", "category": "Laptop", "quantity": 1},
    {"orderId": "ORD-1002", "productId": "102", "name": "Samsung Galaxy S25", "category": "Phone", "quantity": 2},
    {"orderId": "ORD-1003", "productId": "103", "name": "iPad Air", "category": "Tablet", "quantity": 1},
    {"orderId": "ORD-1004", "productId": "108", "name": "Sony WH-1000XM5", "category": "Headphone", "quantity": 3},
    {"orderId": "ORD-1005", "productId": "122", "name": "ThinkPad X1", "category": "Laptop", "quantity": 1},
]


def main():
    print(f"Sender starting. Target queue: '{QUEUE_NAME}'\n")
    try:
        with ServiceBusClient.from_connection_string(CONNECTION_STR) as client:
            with client.get_queue_sender(queue_name=QUEUE_NAME) as sender:
                batch = sender.create_message_batch()
                for order in orders:
                    batch.add_message(ServiceBusMessage(
                        json.dumps(order),
                        content_type="application/json",
                        subject="NewOrder",
                        message_id=order["orderId"],
                        application_properties={"category": order["category"]},
                    ))
                    print(f"Queued: {order['orderId']} - {order['name']} x{order['quantity']}")

                sender.send_messages(batch)
                print(f"\nSent {len(orders)} messages to '{QUEUE_NAME}'.")
    except Exception as e:
        print(f"Sender failed: {e}")


if __name__ == "__main__":
    main()
