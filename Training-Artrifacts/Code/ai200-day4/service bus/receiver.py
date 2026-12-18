import json
import os
from azure.servicebus import ServiceBusClient

# Set these as environment variables, or replace the defaults below
CONNECTION_STR = os.getenv("SERVICEBUS_CONNECTION_STR", "Key")
QUEUE_NAME = os.getenv("SERVICEBUS_QUEUE_NAME", "orders")


def process_order(order: dict):
    """Business logic goes here. Raise an exception to dead-letter the message."""
    if "orderId" not in order or order.get("quantity", 0) <= 0:
        raise ValueError("Invalid order payload")
    print(f"Processing {order['orderId']}: {order['name']} ({order['category']}) x{order['quantity']}")


def main():
    print(f"Receiver started. Listening on queue: '{QUEUE_NAME}' (Ctrl+C to stop)\n")
    try:
        with ServiceBusClient.from_connection_string(CONNECTION_STR) as client:
            # PEEK_LOCK (default): message stays on the queue until we complete it
            with client.get_queue_receiver(queue_name=QUEUE_NAME, max_wait_time=3000) as receiver:
                for msg in receiver:
                    try:
                        order = json.loads(str(msg))
                        process_order(order)
                        receiver.complete_message(msg)       # success -> remove from queue
                        print("  -> completed\n")
                    except Exception as e:
                        print(f"  -> failed: {e}")
                        receiver.dead_letter_message(        # bad message -> dead-letter queue
                            msg, reason="ProcessingError", error_description=str(e)
                        )
                print("No messages for 30 seconds. Receiver stopped.")
    except KeyboardInterrupt:
        print("\nReceiver stopped by user.")
    except Exception as e:
        print(f"Receiver failed: {e}")


if __name__ == "__main__":
    main()
