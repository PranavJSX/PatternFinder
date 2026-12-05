from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
db_path = BASE_DIR.parent / "chroma_db"

client = chromadb.PersistentClient(path=str(db_path))
collection = client.get_or_create_collection(
    name="dark_patterns_kb",
    metadata={"hnsw:space": "cosine"},
)

model = SentenceTransformer("all-MiniLM-L6-v2")

patterns = [
    # Urgency Bias / False Scarcity
    {
        "id": "base-001",
        "pattern_type": "Urgency Bias / False Scarcity",
        "description": "Only a few items left, hurried buying pressure, countdown clocks, limited time availability, selling out fast.",
        "explanation": "The page uses artificial pressure tactics to create false urgency around product stock or timing.",
    },
    {
        "id": "urg-001",
        "pattern_type": "Urgency Bias / False Scarcity",
        "description": "Only 1 left in stock.",
        "explanation": "Low-stock scarcity message designed to pressure immediate purchase.",
    },
    {
        "id": "urg-002",
        "pattern_type": "Urgency Bias / False Scarcity",
        "description": "Limited time deal",
        "explanation": "Time-bounded deal label creating urgency to buy before the offer ends.",
    },
    {
        "id": "urg-003",
        "pattern_type": "Urgency Bias / False Scarcity",
        "description": "Order within 3 hrs 23 mins",
        "explanation": "Delivery countdown window encouraging hurried checkout.",
    },
    {
        "id": "syn-001",
        "pattern_type": "Urgency Bias / False Scarcity",
        "description": "Hurry! 14 other people are looking at this room right now.",
        "explanation": "Artificial social proof and urgency designed to rush booking or purchase decisions.",
    },
    {
        "id": "syn-002",
        "pattern_type": "Urgency Bias / False Scarcity",
        "description": "Flash sale ends in 00:03:45! Don't miss out on massive discounts.",
        "explanation": "A ticking countdown clock intended to induce panic buying.",
    },
    # Sneaked Basket / Forced Add-on
    {
        "id": "base-002",
        "pattern_type": "Sneaked Basket / Forced Add-on",
        "description": "Items automatically added to cart, hidden insurance fees, pre-checked donation or warranty checkboxes.",
        "explanation": "The interface sneaks extra items or charges into your transaction without explicit consent.",
    },
    {
        "id": "sneak-001",
        "pattern_type": "Sneaked Basket / Forced Add-on",
        "description": "Add a Protection Plan",
        "explanation": "Prompts an extra protection plan add-on alongside the main purchase.",
    },
    {
        "id": "sneak-002",
        "pattern_type": "Sneaked Basket / Forced Add-on",
        "description": "Add 1-Year Extended Warranty for ₹599",
        "explanation": "Optional warranty add-on positioned right near the buy/checkout flow.",
    },
    {
        "id": "syn-004",
        "pattern_type": "Sneaked Basket / Forced Add-on",
        "description": "Add 1-year extended protection plan for ₹499 (pre-checked by default).",
        "explanation": "Opt-out design pattern sneaking an extra fee into the final bill.",
    },
    # Confirmshaming
    {
        "id": "base-003",
        "pattern_type": "Confirmshaming",
        "description": "Guilt-tripping language on decline buttons like 'No thanks, I hate saving money' or 'I prefer paying full price'.",
        "explanation": "The interface uses emotional manipulation to shame users into opting into marketing or subscriptions.",
    },
    {
        "id": "syn-003",
        "pattern_type": "Confirmshaming",
        "description": "No thanks, I don't care about my family's financial security.",
        "explanation": "Manipulative decline button text guilting the user into buying insurance.",
    },
]

ids = [item["id"] for item in patterns]
documents = [item["description"] for item in patterns]
metadatas = [
    {
        "pattern_type": item["pattern_type"],
        "explanation": item["explanation"],
    }
    for item in patterns
]

embeddings = model.encode(documents).tolist()

collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=embeddings,
    metadatas=metadatas,
)

print(
    f"Successfully ingested {collection.count()} records into 'dark_patterns_kb' (cosine) at {db_path}"
)
