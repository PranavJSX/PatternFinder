import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import DarkPatternReport, PageContentRequest

from rag_pipeline.rag_pipeline import analyze_text_with_rag

app = FastAPI(title="Anti-Dark-Pattern API", version="1.0")

# Enabling CORS so the chrome extension is able to communicate with the backened
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production we will ommit this, in dev mode this is fine
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


# POST endpoint which receives text from the website to analyze and then evaluates it
@app.post("/analyze", response_model=DarkPatternReport)
async def analyze_page(data: PageContentRequest):
    print(f"[RECIEVED URL]:{data.url}")
    print(f"[TEXT SNIPPET LENGTH]:{len(data.text_snippet)} chars")
    print(f"[HTML CONTENT LENGTH]:{len(data.html_content)} chars")

    result_dict = analyze_text_with_rag(data.url, data.text_snippet or "")
    return DarkPatternReport(**result_dict)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
