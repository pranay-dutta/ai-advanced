import os

from dotenv import load_dotenv
from openai import OpenAI
import numpy

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
API_KEY = os.getenv("API_KEY")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)

# Get the cosine similarity between two vectors
def cosine_similarity(A, B):
    dot = numpy.dot(A, B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    return dot / (norm_a * norm_b)

# Get the embedding for a given text
def get_embedding(text):
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )
    return response.data[0].embedding

# Load the documents from the given folder
def load_documents(folder=KB_FOLDER):
    documents = []
    files = sorted(os.listdir(folder))

    for filename in files:
        if not filename.endswith(".txt"):
            continue

        path = os.path.join(folder, filename)
        with open(path, "r", encoding="utf-8") as f:
            documents.append({"source": filename, "text": f.read()})

    return documents

# Add vector embeddings to the documents
def add_embeddings(documents):
    for doc in documents:
        vector = get_embedding(doc["text"])
        doc["vector"] = vector

    return documents

# Search for the top_k relevant docuements based on the query
def search_documents(query, documents, top_k=3):
    query_vector = get_embedding(query)
    results = []

    for doc in documents:
        score = cosine_similarity(query_vector, doc["vector"])
        results.append({
            "score": score,
            "source": doc["source"],
            "text": doc["text"],
            "size": len(doc["text"])
        })
    results.sort(key=lambda x: x["score"], reverse=True) # descending order
    return results[:top_k]

# Example usage
def test_search(user_query, documents, top_k=3):
    print(f"\nUser query: {user_query}\n")

    results = search_documents(user_query, documents, top_k)

    for r in results:
        print(f"{r['score']:.2f} - {r['source']} - {r['size']} characters")

def main():
    documents = load_documents()
    documents = add_embeddings(documents)

    print(f"We have embedded {len(documents)} documents.")

    user_query = "How many days i will get for maternity leave?"
    test_search(user_query, documents, 3)

if __name__ == "__main__":
    main()