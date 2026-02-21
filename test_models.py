import os
from dotenv import load_dotenv
load_dotenv()
from openai import OpenAI
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
models = client.models.list()
for model in models.data:
    print(model.id)
