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
