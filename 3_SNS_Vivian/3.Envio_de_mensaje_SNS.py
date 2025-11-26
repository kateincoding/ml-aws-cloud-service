

import boto3

REGION = "us-east-1"
PROFILE_NAME = "study"
TOPIC_ARN = "arn:aws:sns:us-east-1:650532568097:MiSNSTopic"

session = boto3.Session(profile_name=PROFILE_NAME, region_name=REGION)
# Create SNS client
sns = session.client('sns')

sns.publish(
    TopicArn=TOPIC_ARN,
    Message='Tu producto fue satisfactoriamente comprado!',
    Subject='Test de Notificación'
)
print("✓ Mensaje publicado !")
