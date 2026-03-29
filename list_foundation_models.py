import boto3

# Definição do profile de credenciais da AWS
boto3.setup_default_session(profile_name='miguelito')

# Cria o cliente Bedrock
bedrock = boto3.client(service_name='bedrock', region_name='us-east-1')

# Lista os modelos disponíveis
models = bedrock.list_foundation_models()

# Exibe os modelos listados
print(models)
