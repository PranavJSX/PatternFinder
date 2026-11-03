import os
import chromeadb
from sentence_transformers import SentenceTransformer

db_path = "./chroma_db"
collection = chromadb.PersistentClient(path=db_path)

model = SentenceTransformer('all-MiniLM-L6-v2')

baseline_patterns = [
    {
        "id": "base-001",
        "category": "Urgency Bias / False Scarcity",
        "description": "Only a few items left, hurried buying pressure, countdown clocks, limited time availability, selling out fast.",
        "explanation": "The page uses artificial pressure tactics to create false urgency around product stock or timing."
    },
    {
        "id": "base-002",
        "category": "Sneaked Basket / Forced Add-on",
        "description": "Items automatically added to cart, hidden insurance fees, pre-checked donation or warranty checkboxes.",
        "explanation": "The interface sneaks extra items or charges into your transaction without explicit consent."
    },
    {
        "id": "base-003",
        "category": "Confirmshaming",
        "description": "Guilt-tripping language on decline buttons like 'No thanks, I hate saving money' or 'I prefer paying full price'.",
        "explanation": "The interface uses emotional manipulation to shame users into opting into marketing or subscriptions."
    }
]

synthetic_patterns = [
    {
        "id": "syn-001",
        "category": "Urgency Bias / False Scarcity",
        "description": "Hurry! 14 other people are looking at this room right now.",
        "explanation": "Artificial social proof and urgency designed to rush booking or purchase decisions."
    },
    {
        "id": "syn-002",
        "category": "Urgency Bias / False Scarcity",
        "description": "Flash sale ends in 00:03:45! Don't miss out on massive discounts.",
        "explanation": "A ticking countdown clock intended to induce panic buying."
    },
    {
        "id": "syn-003",
        "category": "Confirmshaming",
        "description": "No thanks, I don't care about my family's financial security.",
        "explanation": "Manipulative decline button text guilting the user into buying insurance."
    },
    {
        "id": "syn-004",
        "category": "Sneaked Basket / Forced Add-on",
        "description": "Add 1-year extended protection plan for ₹499 (pre-checked by default).",
        "explanation": "Opt-out design pattern sneaking an extra fee into the final bill."
    }
]

all_patterns = baseline_patterns + synthetic_patterns

ids = [item["id"] for item in all_patterns]
documents = [item["description"] for item in all_patterns]
metadatas = [
    {
        "category": item["category"],
        "explanation": item["explanation"]
    }
    for item in all_patterns
]

embeddings = model.encode(documents).tolist()

collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=embeddings,
    metadatas=metadatas
)