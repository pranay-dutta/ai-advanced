import os

import chromadb 
from openai import OpenAI 
from dotenv import load_dotenv

load_dotenv()

EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL")
BASE_URL = os.environ.get("BASE_URL")
API_KEY = os.environ.get("API_KEY")

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)

def get_embedding(text):
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )
    return response.data[0].embedding

chunks = {
    "c0": "Leave Policy - Maternity Leave\nMaternity leave is 26 weeks of paid leave for the first two children.",
    "c1": "Medical Policy - Maternity Cover\nHospitalization for childbirth is covered up to 75,000 rupees.",
    "c2": "Travel Expense - Reimbursement\nSubmit expense claims within 30 days of the trip. Approved claims are reimbursed within 7 working days.",
    "c3": "Tech Docs - Deployment Windows\nProduction deployments are allowed on Tuesdays and Thursdays between 11 AM and 4 PM.",
}


chroma = chromadb.PersistentClient(path="./chromadb_storage")

ids = list(chunks.keys())
documents = list(chunks.values())
embddings = []

for doc in documents:
    embdding = get_embedding(doc)
    embddings.append(embdding)


zorvex_collection = chroma.get_or_create_collection(
    name="zorvex_collection",
    configuration={
        "hnsw": {
            "space": "cosine",
        }
    }
)

query = "When is the production deployment allowed ?"
query_embedding = get_embedding(query)

zorvex_collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=embddings
)

results = zorvex_collection.query(
    query_embeddings=[query_embedding],
    n_results=1 
)
print(results["documents"][0])