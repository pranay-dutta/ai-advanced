import os

from dotenv import load_dotenv
from openai import OpenAI
import numpy

load_dotenv()

client = OpenAI(
    base_url=os.environ.get("BASE_URL"),
    api_key=os.environ.get("API_KEY")
)


def get_embedding(text):
    response = client.embeddings.create(
        model=os.environ.get("EMBEDDING_MODEL"), input=text
    )
    return response.data[0].embedding


def cosine_similarity(A, B):
    """
    Calculate the cosine similarity between two vectors `A` and `B`.
    """
    dot_product = numpy.dot(A, B)
    norm_A = numpy.linalg.norm(A)
    norm_B = numpy.linalg.norm(B)
    return dot_product / (norm_A * norm_B)


text1 = "Jhon is a software engineer"
text2 = "Jhon works at a software company"
text3 = "Goats are amazing animals!"

embedding1 = get_embedding(text1)
embedding2 = get_embedding(text2)
embedding3 = get_embedding(text3)

similarity1_2 = cosine_similarity(embedding1, embedding2)
similarity1_3 = cosine_similarity(embedding1, embedding3)

print(f"Similarity between text1 and text2: {similarity1_2:.2f}")
print(f"Similarity between text1 and text3: {similarity1_3:.2f}")
