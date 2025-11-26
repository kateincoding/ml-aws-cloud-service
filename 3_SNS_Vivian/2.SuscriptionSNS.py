

import boto3

REGION = "us-east-1"
PROFILE_NAME = "study"
TOPIC_ARN = "arn:aws:sns:us-east-1:650532568097:MiSNSTopic"

session = boto3.Session(profile_name=PROFILE_NAME, region_name=REGION)

sns = session.client('sns')

# Suscribimos un email endpoint
sns.subscribe(
    TopicArn=TOPIC_ARN,
    Protocol='email',  # or 'sms', 'lambda', etc.
    Endpoint='clauestradaruiz@gmail.com'
)
print("Solicitud de Suscripción enviada. Revisa tu email para confirmar.")

print("\n📋 Topics disponibles:")
print(sns.list_topics())

print("\n📧 Suscripciones del topic:")
print(sns.list_subscriptions_by_topic(TopicArn=TOPIC_ARN))
