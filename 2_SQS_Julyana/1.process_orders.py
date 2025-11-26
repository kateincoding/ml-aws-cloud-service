import boto3
import json
import time

# Cambia esta URL por la de tu cola real
QUEUE_URL = "https://sqs.us-east-1.amazonaws.com/650532568097/events"
REGION = "us-east-1"
PROFILE_NAME = "study"

# Crear sesión primero
session = boto3.Session(profile_name=PROFILE_NAME, region_name=REGION)
# Luego crear el cliente usando la sesión
sqs = session.client("sqs")
def process_orders():
    print("Esperando pedidos...")

    while True:
        response = sqs.receive_message(
            QueueUrl=QUEUE_URL,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=10
        )

        if "Messages" not in response:
            continue

        for msg in response["Messages"]:
            body = json.loads(msg["Body"])
            receipt_handle = msg["ReceiptHandle"]

            print("\n📦 Nuevo pedido recibido:")
            print(json.dumps(body, indent=4, ensure_ascii=False))

            # Simulación del trabajo real
            print("Procesando pago…")
            time.sleep(2)
            print("Actualizando inventario…")
            time.sleep(2)
            print("Enviando email al cliente…")
            time.sleep(1)

            print("✔️ Pedido procesado correctamente")

            sqs.delete_message(
                QueueUrl=QUEUE_URL,
                ReceiptHandle=receipt_handle
            )
if __name__ == "__main__":
    process_orders()