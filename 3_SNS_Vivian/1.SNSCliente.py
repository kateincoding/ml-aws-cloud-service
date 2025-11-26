

import boto3

REGION = "us-east-1"
PROFILE_NAME = "study"

session = boto3.Session(profile_name=PROFILE_NAME, region_name=REGION)
# Creamos un Cliente SNS usando la sesión
sns = session.client('sns')

# Creamos un topic 
response = sns.create_topic(Name='MiSNSTopic')
topic_arn = response['TopicArn']
print(f"Topic ARN: {topic_arn}")
