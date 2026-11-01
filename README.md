# 🛡️ Anti-Dark-Pattern Copilot

An AI-powered Chrome extension and high-performance backend designed to detect and expose deceptive user interface patterns (dark patterns) on e-commerce and shopping websites in real-time.

---

## 🏗️ System Architecture

The application follows a decoupled client-server architecture, bridging modern browser APIs with a robust Python AI service:

1. **Client Layer (Chrome Extension - Manifest V3):** The user clicks the extension popup on any shopping page. A script safely inspects the DOM body text, packages the content, and issues a secure `fetch` request to the backend.
2. **API Gateway & Validation Layer (FastAPI & Pydantic):** FastAPI receives the request payload, validating schema compliance using strict Pydantic models to ensure high type safety and prevent malformed data injection.
3. **Intelligence Layer (RAG / Detection Engine):** Processes the text snippet against known behavioral signatures (e.g., Urgency Bias, False Scarcity, Forced Continuity) to return confidence ratings and structured explanations.

---

## 🧰 Technology Stack

- **Backend Framework:** FastAPI (Python) for asynchronous request handling and high throughput.
- **Data Validation:** Pydantic v2 for robust schema validation and clean payload contracts.
- **Server Runtime:** Uvicorn ASGI server with live-reload enabled for development.
- **Browser Extension:** Google Chrome Extension Manifest V3 (`activeTab`, `scripting` permissions).
- **Frontend UI (Extension Popup):** Vanilla JavaScript, HTML5, and modern CSS3.

---

## 📂 Folder Structure

```text
dark_pattern_detector/
├── backend/                  # FastAPI Application Core
│   ├── main.py               # API routes, CORS middleware, and analysis logic
│   └── models.py             # Pydantic request/response schemas (future expansion)
├── extension/                # Chrome Extension (Manifest V3)
│   ├── manifest.json         # Extension configuration & host permissions
│   ├── popup.html            # Extension popup UI layout & styling
│   └── popup.js              # Tab text extraction & API fetch logic
├── .gitignore                # Ignored build files, caches, and environments
└── README.md                 # Project documentation and architecture guide
```

## Architecture

```text
+-------------------------------------------------------------+
|                     Google Chrome Browser                   |
|                                                             |
|   +-------------------+         +-----------------------+   |
|   | Active Tab (DOM)  | ------> | Extension Popup UI    |   |
|   | (Shopping Site)   |         | (popup.js / HTML)     |   |
|   +-------------------+         +-----------+-----------+   |
+---------------------------------------------|---------------+
                                              | HTTP POST (JSON)
                                              | with full page text
                                              v
+---------------------------------------------+---------------+
|                      FastAPI Backend Engine                 |
|                                                             |
|   +-----------------------------------------------------+   |
|   | CORS Middleware & Pydantic Request Validation       |   |
|   +--------------------------+--------------------------+   |
|                              v                              |
|   +-----------------------------------------------------+   |
|   | 1. Text Chunking & Preprocessing                    |   |
|   +--------------------------+--------------------------+   |
|                              v                              |
|   +-----------------------------------------------------+   |
|   | 2. NumPy-based Mock Embeddings & Vector Generation  |   |
|   +--------------------------+--------------------------+   |
|                              v                              |
|   +-----------------------------------------------------+   |
|   | 3. Cosine Similarity Search against Dark Patterns   |   |
|   +--------------------------+--------------------------+   |
|                              v                              |
|   +-----------------------------------------------------+   |
|   | Structured Response Model (DetectionReport)         |   |
|   +-----------------------------------------------------+   |
+-------------------------------------------------------------+
```

## 🏗️ Pipeline Execution Architecture

The dark pattern detection pipeline ingests target web pages via a headless browser, processes them concurrently through rule-based heuristics and an LLM classifier, and outputs a structured deception report.

```mermaid
graph TD
    A[Playwright / Puppeteer Ingest <br/> DOM Tree, Text, Screenshots] --> B[Rule-Based Engine <br/> - Pre-checked inputs <br/> - Drip price delta <br/> - Hidden cancel links]
    A --> C[LLM Classifier <br/> - Confirmshaming text <br/> - Fake urgency/scarcity <br/> - Disguised copy]
    B --> D[Dark Pattern Report JSON <br/> Category, Severity, Element Bounding]
    C --> D
```

# Dark Pattern Report JSON Schema

Below is the standardized JSON schema used to represent dark pattern findings generated by the detection pipeline.

## Example JSON Output

```json
{
  "scanned_url": "[https://example-booking-site.com/checkout](https://example-booking-site.com/checkout)",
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
      "category": "Sneak into Basket",
      "type": "Visual/Layout",
      "severity": "High",
      "confidence": 0.95,
      "description": "Travel insurance was automatically added to the cart via a pre-checked input element without explicit user confirmation.",
      "target_element": {
        "tag": "input",
        "id": "opt-in-insurance",
        "css_selector": "#checkout-form > div.addons > input[type='checkbox']",
        "xpath": "//*[@id='opt-in-insurance']",
        "text_content": "",
        "bounding_box": {
          "x": 240,
          "y": 680,
          "width": 18,
          "height": 18
        }
      },
      "detection_source": "Rule-Based Engine"
    },
    {
      "id": "dp-002",
      "category": "Confirmshaming",
      "type": "Copy-based",
      "severity": "Medium",
      "confidence": 0.89,
      "description": "Secondary decline button uses emotionally manipulative phrasing to discourage opting out.",
      "target_element": {
        "tag": "button",
        "id": "decline-discount-btn",
        "css_selector": "button.btn-secondary-link",
        "xpath": "//button[contains(text(), 'No thanks')]",
        "text_content": "No thanks, I prefer paying full price for my flights",
        "bounding_box": {
          "x": 410,
          "y": 920,
          "width": 320,
          "height": 45
        }
      },
      "detection_source": "LLM Classifier"
    },
    {
      "id": "dp-003",
      "category": "Fake Urgency",
      "type": "Behavioral",
      "severity": "Medium",
      "confidence": 0.82,
      "description": "Static countdown timer resets on page refresh to artificially pressure purchase decisions.",
      "target_element": {
        "tag": "div",
        "id": "deal-timer-banner",
        "css_selector": "div.banner-timer",
        "xpath": "//*[@id='deal-timer-banner']",
        "text_content": "Hurry! Deal expires in 04:59",
        "bounding_box": {
          "x": 0,
          "y": 0,
          "width": 1280,
          "height": 50
        }
      },
      "detection_source": "LLM Classifier"
    }
  ]
}
```
