import numpy as np
from pathlib import Path
from typing import List
from sentence_transformers import SentenceTransformer
import chromadb
model = SentenceTransformer('all-MiniLM-L6-v2')

BASE_DIR = Path(__file__).resolve().parent
CHROMA_PATH = BASE_DIR.parent/"chroma_db"
client = chromadb.PersistentClient(path=str(CHROMA_PATH))
collection = client.get_collection(name="dark_patterns_kb")
   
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
def analyze_text_with_rag(url:str, page_text:str):
    chunks = [chunk.strip() for chunk in page_text.split('.') if len(chunk.strip())> 10]
    
    if not chunks:
        chunks = [page_text]

    results = collection.query(
        query_texts=chunks,
        n_results=1
    )

    if results and results['distances'] and results['distances'][0]:
        distance = results['distances'][0][0]
        similarity_score = 1.0 - distance

        if similarity_score > 0.55:
            metadata = results['metadatas'][0][0]
            matched_data = results['documents'][0][0]
            confidence = round(float(similarity_score), 2)
            return {
                "scanned_url": "url",
                "deception_score": int(confidence * 100),
                "summary":{
                    "total_patterns_detected":1,
                    "high_severity_count": 1 if confidence > 0.9 else 0,
                    "medium_severity_count:": 1 if 0.7 < confidence <= 0.9 else 0,
                    "low_severity_count": 1 if 0.7 <= confidence else 0, 
                },
                "detected_patterns":[{
                    "id": "dp-chroma-001",
                    "category": metadata["pattern_type"],
                    "pattern_type": "Copy/Behaviourl",
                    "severity":"High" if confidence > 0.9 else "medium",
                    "confidence_score": confidence,
                    "explanation": metadata["explanation"],
                    "target_element": {
                        "tag": "div",
                        "id": "detected-pattern-block",
                        "css_selector": "body",
                        "xpath": "/html/body",
                        "text_content": matched_data,
                        "bounding_box": {
                            "x": 0,
                            "y": 0,
                            "width": 100,
                            "height": 50
                        }
                    },
                    "detection_source": "ChromaDB Vector store",
                }],
            }

    return {
        "scanned_url":url,
        "deception_score": 0,
        "summary" : {
            "total_patterns_detected": 0,
            "high_severity_count": 0,
            "medium_severity_count": 0,
            "low_severity_count": 0
        },
        "detected_patterns": []
    }

    



