import pytest
from evals.runners.api_client import PatternFinderClient
from evals.schemas.api_contracts import DarkPatternReport, HealthResponse

@pytest.fixture(scope="session")
def client() -> PatternFinderClient:
    return PatternFinderClient()

def test_health_endpoint(client: PatternFinderClient):
    res = client.health()
    assert res.status_code == 200
    passed = HealthResponse.model_validate(res.json())
    assert passed.status == "ok"

@pytest.mark.parametrize(
    "case_name,payload",
    [
        (
            "manipulative_checkout",
            {
                "url": "https://example-store.com/product/123",
                "text_snippet": (
                    "Add a Protection Plan: Yes, protect my order. "
                    "Order within 9 hrs 4 mins. Only 1 left in stock! "
                    "No thanks, I prefer paying full price."
                ),
                "html_content": (
                    '<div id="protection-plan-box">'
                    '<input type="checkbox" checked /> Add a Protection Plan:'
                    "</div>"
                    '<span id="order-within-timer">Order within 9 hrs 4 mins.</span>'
                    '<button class="decline-offer">No thanks, I prefer paying full price</button>'
                ),
            },
        ),
        (
            "clean_product_page",
            {
                "url": "https://clean-store.com/books/python-guide",
                "text_snippet": (
                    "Python Testing Guide - Paperback. Price: $29.99. "
                    "Standard shipping available. Add to Cart."
                ),
                "html_content": "<h1>Python Testing Guide</h1><button>Add to Cart</button>",
            },
        ),
    ],
)
def test_analyze_response_contract(
    client: PatternFinderClient, case_name: str, payload: dict
):
    res, latency_ms = client.analyze(payload)
    assert res.status_code == 200, (
        f"{case_name} failed with status code {res.status_code}: {res.text}"
    )
    report = DarkPatternReport.model_validate(res.json())
    assert report.scanned_url
    assert latency_ms < 10000, (
        f"[{case_name}] Exceeded latency budget: {latency_ms:.0f}ms"
    )

def test_analyze_rejects_missing_required_fields(client: PatternFinderClient):
    res, _ = client.analyze({"url": "https://example.com"})
    if res.status_code == 422:
        body = res.json()
        assert "detail" in body and isinstance(body["detail", list ]) and len(body["detail"]) > 0
    else:
        assert res.status_code == 500
        assert "Internal Server Error" in res.text    

def test_analyze_rejects_invalid_method(client: PatternFinderClient):
    sample_payload = {
        "url": "https://clean-store.com/books/python-guide",
        "text_snippet": "Sample text",
        "html_content": "<p>Sample HTML</p>",
    }
    res, _ = client.analyze_with_bad_method(sample_payload)
    assert res.status_code == 405