# 🛡️ Anti-Dark-Pattern (PatternFinder)

An AI-powered Chrome extension and FastAPI backend that detects and highlights deceptive user interface patterns (dark patterns) on shopping and e-commerce pages automatically while keeping false positives and backend load low.

## ✨ Key Features

- **Automatic Page-Load Scanning:** Runs automatically via a Manifest V3 content script (`content.js`) and service worker (`background.js`) with debouncing, URL deduplication, and SPA navigation support (`pushState`, `popstate`, `hashchange`).
- **Local Pre-Scan Gatekeeper:** Checks lightweight shopping, price, urgency, and form/checkbox signals in the browser before calling the backend, avoiding unnecessary requests on neutral pages.
- **Noise-Reduced Highlighting (`count > 2`):** Only overlays visual highlights and floating category badges when more than two patterns are detected (`detected_patterns.length > 2`), preventing visual clutter on clean or low-signal pages.
- **Precision Filtering:** Combines `SentenceTransformer` embeddings and ChromaDB similarity search with `BENIGN_PHRASES` and `WARRANTY_BADGE_RE` filters to ignore benign shipping/delivery details and standard manufacturer warranty badges.
- **CI Quality Gates:** Enforces formatting, linting, and repository checks via GitHub Actions pull request workflows.

---

## 🏗️ System Architecture

```text
+-------------------------------------------------------------------+
|                        Google Chrome Browser                      |
|                                                                   |
|  +-----------------------+     +-------------------------------+  |
|  | content.js            | --> | background.js (Service Worker)|  |
|  | - Pre-scan gatekeeper |     | - Proxies POST /analyze       |  |
|  | - >2 threshold check  |     +---------------+---------------+  |
|  | - DOM highlights/pills|                     |                  |
|  +-----------------------+                     |                  |
|  +-----------------------+                     |                  |
|  | popup.html / popup.js | <-------------------+                  |
|  | - Cached & manual scan|                     |                  |
|  +-----------------------+                     v                  |
+------------------------------------------------|------------------+
                                                 | HTTP POST /analyze
                                                 v
+-------------------------------------------------------------------+
|                        FastAPI Backend                            |
|                                               # 🛡️ Anti-Dark-Pattern Copilot (PatternFinder)

An AI-powered Chrome extension and FastAPI backend that detects and exposes deceptive user interface patterns (dark patterns) on e-commerce and shopping websites automatically—combining lightweight browser-side gating with vector similarity search to reduce false positives and keep backend load low.
```

## ✨ Key Features

- **Automatic Page-Load Scanning:** Runs automatically via a Manifest V3 content script (`content.js`) and service worker (`background.js`) with debouncing, URL deduplication, and single-page app (SPA) navigation handling (`pushState`, `popstate`, `hashchange`).
- **Local Pre-Scan Gatekeeper:** Evaluates shopping, pricing, urgency, and form/checkbox signals locally before calling the backend so neutral or non-shopping pages do not trigger unnecessary API requests.
- **Payload Optimization:** Caps text snippets and only extracts/transmits HTML when relevant input elements (such as checkboxes) are present.
- **Noise-Reduced Highlighting (`count > 2`):** Highlights suspicious elements with high-contrast rings, floating category badges, and smooth scroll navigation only when more than two dark patterns are detected (`detected_patterns.length > 2`).
- **Precision Filtering:** Combines `SentenceTransformer` embeddings and ChromaDB similarity search with `BENIGN_PHRASES` and `WARRANTY_BADGE_RE` filters to ignore benign delivery/shipping text and standard manufacturer warranty badges while still surfacing actionable add-ons and urgency cues.
- **CI Quality Gates:** Enforces formatting, linting, and pull request checks via Black, Ruff, Prettier, and GitHub Actions.

---

## 🧰 Technology Stack

- **Backend Framework:** FastAPI, Uvicorn, Pydantic v2, BeautifulSoup4
- **Vector Search & Embeddings:** ChromaDB, SentenceTransformers (`all-MiniLM-L6-v2`)
- **Browser Extension:** Chrome Extension Manifest V3 (`activeTab`, `scripting`, `storage`, `background.service_worker`, `content_scripts`), HTML5, CSS3, JavaScript
- **Code Quality & CI:** Black, Ruff, Prettier, GitHub Actions

---

## 📂 Folder Structure

```text
PatternFinder/
├── .github/
│   └── workflows/            # GitHub Actions PR & CI quality workflows
├── backend/
│   ├── main.py               # FastAPI routes, CORS middleware & /analyze endpoint
│   ├── rag_pipeline.py       # Chunk extraction, filters, embeddings & ChromaDB search
│   └── ingest_data.py        # Seed/ingest dark pattern reference data
├── extension/
│   ├── manifest.json         # Manifest V3 configuration, permissions & scripts
│   ├── background.js         # Service worker proxy for backend requests
│   ├── content.js            # Pre-scan gatekeeper, >2 rule & DOM highlighter
│   ├── popup.html            # Extension popup layout & styling
│   └── popup.js              # Popup UI, cached results & manual scan trigger
├── .gitignore
└── README.md                    |
|  1. Pydantic Request Validation & HTML/Text Preprocessing         |
|  2. Chunk Extraction + BENIGN_PHRASES & WARRANTY_BADGE_RE Filter  |
|  3. SentenceTransformer Embeddings + ChromaDB Vector Search       |
|  4. Structured Detection Report (deception_score, patterns)       |
+-------------------------------------------------------------------+
```

## Local setup and Usage

1.  `cd backend`

    `python -m venv .venv`

    ### Windows (PowerShell):

    `.venv\Scripts\Activate.ps1`

    ### macOS/Linux:

    `source .venv/bin/activate`

    ````pip install -r requirements.txt
        python ingest_data.py
        uvicorn main:app --host 127.0.0.1 --port 8000 --reload```
    ````

2.  Load the Chrome Extension

    Open `chrome://extensions` and enable Developer mode.

    Click Load unpacked and select the extension/ folder.

    Visit a shopping or product page—content.js performs local pre-scan checks automatically and applies highlights when detected_patterns.length > 2.

## 📄 Example Detection Report

```
{
  "scanned_url": "https://example-store.com/product/123",
  "timestamp": "2026-10-30T12:56:00Z",
  "deception_score": 78,
  "summary": {
    "total_patterns_detected": 3,
    "high_severity_count": 1,
    "medium_severity_count": 2,
    "low_severity_count": 0
  },
  "detected_patterns": [
    {
      "id": "dp-001",
      "category": "Sneaked Basket / Forced Add-on",
      "severity": "High",
      "confidence": 0.95,
      "explanation": "Add-on protection or insurance option presented alongside purchase flow.",
      "target_element": {
        "css_selector": "#protection-plan-box",
        "text_content": "Add a Protection Plan:"
      }
    },
    {
      "id": "dp-002",
      "category": "Urgency Bias / False Scarcity",
      "severity": "Medium",
      "confidence": 0.89,
      "explanation": "Time-limited delivery or order countdown creates purchase pressure.",
      "target_element": {
        "css_selector": "#order-within-timer",
        "text_content": "Order within 9 hrs 4 mins."
      }
    },
    {
      "id": "dp-003",
      "category": "Confirmshaming",
      "severity": "Medium",
      "confidence": 0.82,
      "explanation": "Decline option uses guilt or manipulative framing to discourage opting out.",
      "target_element": {
        "css_selector": "button.decline-offer",
        "text_content": "No thanks, I prefer paying full price"
      }
    }
  ]
}
```
