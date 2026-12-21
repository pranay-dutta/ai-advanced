import os

from dotenv import load_dotenv
from openai import OpenAI
import numpy
import json

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
API_KEY = os.getenv("API_KEY")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")
VECTOR_STORE_FILE = os.getenv("VECTOR_STORE_FILE")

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
def add_embeddings(chunks):
    for chunk in chunks:
        vector = get_embedding(chunk["text"])
        chunk["vector"] = vector

    return chunks

# Search for the top_k relevant chunks based on the query
def search(query, chunks, top_k=3):
    query_vector = get_embedding(query)
    results = []

    for chunk in chunks:
        score = cosine_similarity(query_vector, chunk["vector"])
        results.append({
            "score": score,
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "size": len(chunk["text"])
        })
    results.sort(key=lambda x: x["score"], reverse=True) # descending order
    return results[:top_k]

# Example usage
def test_search(user_query, chunks, top_k=3):
    print(f"\nUser query: {user_query}\n")

    results = search(user_query, chunks, top_k)

    for r in results:
        print(f"{r['score']:.2f} - {r['source']} - {r['size']} characters")
        print(f"{r['text']}\n")

# Breaks the document into chunks based on double newlines
def chunk_document(document):
    document_chunks = []
    chunk_id = 0

    for part in document["text"].split("\n\n"):
        part = part.strip()
        if part:
            document_chunks.append({
                "source": document["source"],
                "chunk_id": chunk_id,
                "text": part
            })
            chunk_id += 1
    return document_chunks

# Create chunks for all documents in the KB_FOLDER
def create_chunks():
    documents = load_documents()
    chunks = []
    for doc in documents:
        chunks.extend(chunk_document(doc))
    return chunks

# Will store chunks with vector embeddings in a file
def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=4)

# Load chunks with vector embeddings from a file
def load_vector_store():
    with open(VECTOR_STORE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
 

def main():
    chunks = []

    if os.path.exists(VECTOR_STORE_FILE):
        chunks = load_vector_store()
        print(f"Loaded {len(chunks)} chunks from vector store from {VECTOR_STORE_FILE}.")
    else:
        chunks = create_chunks()
        chunks = add_embeddings(chunks)
        save_vector_store(chunks)
        print(f"Created and saved {len(chunks)} chunks to {VECTOR_STORE_FILE}.")

    print(f"We have embedded {len(chunks)} chunks.")

    user_query = "What are the benefits of maternity leave?"
    test_search(user_query, chunks, 3)

if __name__ == "__main__":
    main()