import re
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

BASE_DIR = Path(__file__).resolve().parent
CHROMA_PATH = BASE_DIR.parent / "chroma_db"
client = chromadb.PersistentClient(path=str(CHROMA_PATH))
collection = client.get_or_create_collection(
    name="dark_patterns_kb",
    metadata={"hnsw:space": "cosine"},
)

SIGNAL_KEYWORDS = (
    "left in stock",
    "only 1",
    "only 2",
    "only 3",
    "hurry",
    "limited time",
    "deal",
    "order within",
    "expires",
    "ends in",
    "warranty",
    "protection plan",
    "no thanks",
    "hate saving",
    "full price",
    "saving",
)

BENIGN_PHRASES = (
    "delivering to",
    "update location",
    "days service centre",
    "days replacement",
    "pay on delivery",
    "free delivery",
    "top brand",
    "amazon delivered",
    "ships from",
    "sold by",
    "secure transaction",
)

# Matches standalone manufacturer warranty badges like "1 Year Warranty", "2 Years Warranty", "6 Months Warranty"
# while NOT matching actionable upsells like "Add a Protection Plan" or "Add 2 Year Extended Warranty"
WARRANTY_BADGE_RE = re.compile(
    r"^(?:\d+\s*(?:year|years|yr|yrs|month|months|mo|mos)\s+warranty|warranty\s+policy)$",
    re.IGNORECASE,
)


def _extract_chunks(page_text: str, max_chunks: int = 150) -> list[str]:
    # Split on newlines and sentence boundaries without breaking short UI lines
    raw_candidates = re.split(r"[\r\n]+|[!?]+|\.\s+", page_text)

    cleaned = []
    seen = set()
    for part in raw_candidates:
        text = re.sub(r"\s+", " ", part).strip(" .-\t\r\n")
        low = text.lower()
        if len(text) < 10 or len(text) > 260:
            continue
        if (
            "or its affiliates" in low
            or "conditions of use" in low
            or "privacy notice" in low
        ):
            continue
        if any(b in low for b in BENIGN_PHRASES):
            continue
        if low not in seen:
            seen.add(low)
            cleaned.append(text)

    if not cleaned:
        fallback = re.sub(r"\s+", " ", page_text).strip()
        return [fallback[:260]] if fallback else []

    # Prioritize chunks containing urgency/scarcity/add-on cues so buy-box copy is evaluated
    priority = [c for c in cleaned if any(k in c.lower() for k in SIGNAL_KEYWORDS)]
    others = [c for c in cleaned if c not in priority]

    selected = (priority[:80] + others[: max_chunks - min(80, len(priority))])[
        :max_chunks
    ]
    return selected


def analyze_text_with_rag(url: str, page_text: str):
    if not page_text or not page_text.strip():
        return {
            "scanned_url": url,
            "deception_score": 0,
            "summary": {
                "total_patterns_detected": 0,
                "high_severity_count": 0,
                "medium_severity_count": 0,
                "low_severity_count": 0,
            },
            "detected_patterns": [],
        }

    chunks = _extract_chunks(page_text, max_chunks=150)
    if not chunks:
        return {
            "scanned_url": url,
            "deception_score": 0,
            "summary": {
                "total_patterns_detected": 0,
                "high_severity_count": 0,
                "medium_severity_count": 0,
                "low_severity_count": 0,
            },
            "detected_patterns": [],
        }

    query_embeddings = model.encode(chunks).tolist()
    results = collection.query(
        query_embeddings=query_embeddings,
        n_results=1,
    )

    scored = []
    distances_per_chunk = results.get("distances") or []
    for idx, dist_list in enumerate(distances_per_chunk):
        if not dist_list:
            continue
        # With hnsw:space="cosine", distance is in [0, 2], so similarity is 1 - distance
        similarity = 1.0 - float(dist_list[0])
        metadata = results["metadatas"][idx][0]
        document = results["documents"][idx][0]
        pattern_label = (
            metadata.get("pattern_type") or metadata.get("category") or "Dark Pattern"
        )
        scored.append((similarity, chunks[idx], metadata, document, pattern_label))

    scored.sort(key=lambda item: item[0], reverse=True)
    print(
        "[RAG TOP 3]:",
        [(round(s, 4), label, c[:60]) for s, c, _, _, label in scored[:3]],
    )

    threshold = 0.35
    detected_patterns = []
    high_count = 0
    medium_count = 0
    low_count = 0

    for similarity, matched_chunk, metadata, matched_doc, category in scored:
        if similarity < threshold:
            break

        confidence = round(max(0.0, min(1.0, similarity)), 2)

        if confidence > 0.70:
            severity = "High"
            high_count += 1
        elif confidence > 0.50:
            severity = "Medium"
            medium_count += 1
        else:
            severity = "Low"
            low_count += 1

        explanation = metadata.get(
            "explanation", "Potential manipulative design pattern detected."
        )

        detected_patterns.append(
            {
                "id": f"dp-chroma-{len(detected_patterns) + 1:03d}",
                "category": category,
                "pattern_type": "Copy/Behavioral",
                "severity": severity,
                "confidence_score": confidence,
                "explanation": f"{explanation} (Matched text: '{matched_chunk[:120]}')",
                "target_element": {
                    "tag": "div",
                    "id": "detected-pattern-block",
                    "css_selector": "body",
                    "xpath": "/html/body",
                    "text_content": matched_doc,
                    "bounding_box": {
                        "x": 0,
                        "y": 0,
                        "width": 100,
                        "height": 50,
                    },
                },
                "detection_source": "ChromaDB Vector store",
            }
        )

        if len(detected_patterns) >= 5:
            break

    top_confidence = (
        detected_patterns[0]["confidence_score"] if detected_patterns else 0.0
    )
    deception_score = min(100, int(top_confidence * 100))

    return {
        "scanned_url": url,
        "deception_score": deception_score,
        "summary": {
            "total_patterns_detected": len(detected_patterns),
            "high_severity_count": high_count,
            "medium_severity_count": medium_count,
            "low_severity_count": low_count,
        },
        "detected_patterns": detected_patterns,
    }
