import json
import os
from azure.servicebus import ServiceBusClient, ServiceBusMessage

# Set these as environment variables, or replace the defaults below
CONNECTION_STR = os.getenv("SERVICEBUS_CONNECTION_STR", "Key")
TOPIC_NAME = os.getenv("SERVICEBUS_TOPIC_NAME", "product-orders")

orders = [
    {"orderId": "ORD-1001", "name": "Surface Laptop 6", "category": "Laptop", "quantity": 1},
    {"orderId": "ORD-1002", "name": "Samsung Galaxy S25", "category": "Phone", "quantity": 2},
    {"orderId": "ORD-1003", "name": "iPad Air", "category": "Tablet", "quantity": 1},
    {"orderId": "ORD-1004", "name": "Sony WH-1000XM5", "category": "Headphone", "quantity": 3},
    {"orderId": "ORD-1005", "name": "ThinkPad X1", "category": "Laptop", "quantity": 1},
]


def main():
    print(f"Publishing to topic: '{TOPIC_NAME}'\n")
    try:
        with ServiceBusClient.from_connection_string(CONNECTION_STR) as client:
            with client.get_topic_sender(topic_name=TOPIC_NAME) as sender:
                batch = sender.create_message_batch()
                for order in orders:
                    batch.add_message(ServiceBusMessage(
                        json.dumps(order),
                        content_type="application/json",
                        subject="NewOrder",
                        message_id=order["orderId"],
                        # Subscription filters match on this property
                        application_properties={"category": order["category"]},
                    ))
                    print(f"Published: {order['orderId']} - {order['name']} [{order['category']}]")

                sender.send_messages(batch)
                print(f"\nPublished {len(orders)} messages to '{TOPIC_NAME}'.")
    except Exception as e:
        print(f"Publisher failed: {e}")


if __name__ == "__main__":
    main()
