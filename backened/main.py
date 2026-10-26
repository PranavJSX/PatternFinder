from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import PageContentRequest, DetectionReport


app = FastAPI(title="Anti-Dark-Pattern API", version="1.0")

# Enabling CORS so the chrome extension is able to communicate with the backened
app.add_middleware(
    CORSMiddleware, 
    allow_origins = ["*"], # In production we will ommit this, in dev mode this is fine
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
)

# POST endpoint which receives text from the website to analyze and then evaluates it
@app.post("/analyze", response_model=DetectionReport)
async def analyze_page(data:PageContentRequest):
    print(f"[RECIEVED URL]: {data.url}")
    print(f"[TEXT SNIPPET LENGTH]: {len(data.text_snippet)} chars")

    # Debugging step
    print(f"[SNIPPET PREVIEW] : {data.text_snippet[:500]}...")

    # Mock detection logic
    text_lower = data.text_snippet.lower()

    if "only 1 left" in text_lower or "hurry" in text_lower or "countdown" in text_lower:
        return DetectionReport(
            is_dark_pattern=True,
            pattern_type="Urgency Bias / False Security",
            confidence_score=0.92,
            explanation="The page uses pressure tactics to create false urgency around stock availablity"
        )

    return DetectionReport(
        is_dark_pattern=False,
        pattern_type=None,
        confidence_score=0.0,
        explanation="No obvious dark patterns detected in the snippet"
    )

if __name__=="__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)                                                                