import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

DARK_PATTERN_KB = [
    {
        "pattern_type": "Urgency Bias / False Scarcity",
        "description": "Only a few items left, hurried buying pressure, countdown clocks, limited time availability, selling out fast.",
        "explanation": "The page uses artificial pressure tactics to create false urgency around product stock or timing."
    },
    {
        "pattern_type": "Sneaked Basket / Forced Add-on",
        "description": "Items automatically added to cart, hidden insurance fees, pre-checked donation or warranty checkboxes.",
        "explanation": "The interface sneaks extra items or charges into your transaction without explicit consent."
    },
    {
        "pattern_type": "Confirmshaming",
        "description": "Guilt-tripping language on decline buttons like 'No thanks, I hate saving money' or 'I prefer paying full price'.",
        "explanation": "The interface uses emotional manipulation to shame users into opting into marketing or subscriptions."
    }
    # Add more patterns here...
]

# funciton to calculate cosine similarity between 2 arrays
def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    dot_product = np.dot(vec_a, vec_b)
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return float(dot_product/(norm_a*norm_b))

# funciton to create embeddings of different strings
# mock only
def get_mock_embeddings(text:str) -> np.ndarray:
    np.random.seed(len(text))
    return np.random.rand(128)

# chunks texts, generates embeddings and do a vector search against our knowledge base
def analyze_text_with_rag(page_text:str):
    chunks = [chunk.strip() for chunk in page_text.split('.') if len(chunk.strip())> 10]

    if not chunks:
        chunks = [page_text]

    kb_descriptions = [item["description"] for item in DARK_PATTERN_KB]
    kb_embeddings = model.encode(kb_descriptions)

    chunk_embeddings = model.encode(chunks)

    best_match = None
    highest_score = 0.0

    for i, chunk_vec in enumerate(chunk_embeddings):
        for j, kb_vec in enumerate(kb_embeddings):
            score = cosine_similarity(chunk_vec, kb_vec)

            if score > highest_score:
                highest_score = score
                best_match = DARK_PATTERN_KB[j]

    if highest_score > 0.55 and best_match:    
        return {
            "is_dark_pattern": True,
            "pattern_type": best_match["pattern_type"],
            "confidence_score": round(float(highest_score), 2),
            "explanation": best_match["explanation"]
        }

    return {
        "is_dark_pattern": False,
        "pattern_type": None,
        "confidence_score": round(float(highest_score), 2),
        "explanation": "No matching semantic dark patterns found via vector search."
    }

    



