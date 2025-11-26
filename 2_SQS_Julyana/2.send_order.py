import boto3
import json

# Cambia esta URL por la de tu cola real
QUEUE_URL = "https://sqs.us-east-1.amazonaws.com/650532568097/events"
REGION = "us-east-1"
PROFILE_NAME = "study"
# REGION = "eu-north-1"

# Crear sesión primero
session = boto3.Session(profile_name=PROFILE_NAME, region_name=REGION)
# Luego crear el cliente usando la sesión
sqs = session.client("sqs")

def send_order():
    order = {
        "order_id": "ORD-001",
        "user": "clau@example.com",
        "items": [
            {"product": "Adidas Samba OG", "qty": 1},
            {"product": "Calcetines deportivos", "qty": 2}
        ],
        "total": 159.99
    }

    response = sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps(order)
    )

    print("Pedido enviado ✔️")
    print("Message ID:", response["MessageId"])


if __name__ == "__main__":
    send_order()