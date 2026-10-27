import numpy as np

DARK_PATTERN_KB = [
    {
        "pattern_type": "Urgency Bias / False Scarcity",
        "description": "Only a few items left, hurried buying pressure, countdown clocks, limited time availability.",
        "explanation": "The page uses artificial pressure tactics to create false urgency around product stock or timing."
    },
    {
        "pattern_type": "Sneaked Basket / Forced Add-on",
        "description": "Items automatically added to cart, hidden insurance fees, pre-checked checkboxes.",
        "explanation": "The interface sneaks extra items or charges into your transaction without explicit consent."
    },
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


