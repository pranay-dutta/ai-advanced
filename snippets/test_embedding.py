import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.environ.get("BASE_URL"),
    api_key=os.environ.get("API_KEY")
)

text1 = "Hello my name is John"
text2 = "Jhon is my friend"
text3 = "Goats are amazing animals!"

response = client.embeddings.create(
    model=os.environ.get("EMBEDDING_MODEL"),
    input=[text1, text2, text3]
)

for emb in response.data:
    print(emb.embedding[:5])  # Print the first 5 dimensions of each embedding
