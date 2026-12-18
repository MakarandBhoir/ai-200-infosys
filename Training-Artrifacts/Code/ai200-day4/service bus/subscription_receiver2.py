import json
import os
import sys
from azure.servicebus import ServiceBusClient

# Set these as environment variables, or replace the defaults below
CONNECTION_STR = os.getenv("SERVICEBUS_CONNECTION_STR", "Key")
TOPIC_NAME = os.getenv("SERVICEBUS_TOPIC_NAME", "product-orders")

# Pass the subscription name as an argument, e.g.: python subscription_receiver.py laptop-sub
SUBSCRIPTION_NAME = sys.argv[1] if len(sys.argv) > 1 else "all-orders-sub2"


def main():
    print(f"Receiver started. Topic: '{TOPIC_NAME}', Subscription: '{SUBSCRIPTION_NAME}' (Ctrl+C to stop)\n")
    try:
        with ServiceBusClient.from_connection_string(CONNECTION_STR) as client:
            with client.get_subscription_receiver(
                topic_name=TOPIC_NAME,
                subscription_name=SUBSCRIPTION_NAME,
                max_wait_time=3000,
            ) as receiver:
                for msg in receiver:
                    try:
                        order = json.loads(str(msg))
                        print(f"[{SUBSCRIPTION_NAME}] {order['orderId']}: {order['name']} ({order['category']}) x{order['quantity']}")
                        receiver.complete_message(msg)
                    except Exception as e:
                        print(f"  -> failed: {e}")
                        receiver.dead_letter_message(msg, reason="ProcessingError", error_description=str(e))
                print("No messages for 30 seconds. Receiver stopped.")
    except KeyboardInterrupt:
        print("\nReceiver stopped by user.")
    except Exception as e:
        print(f"Receiver failed: {e}")


if __name__ == "__main__":
    main()
