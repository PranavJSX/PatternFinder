import time
import httpx
from evals.config.settings import EvalSettings

class PatternFinderClient:
    def __init__(self, settings: EvalSettings | None = None):
        self.settings = settings or EvalSettings()

    def _request_with_retry(self, method: str, path: str, **kwargs) -> httpx.Response:
        url = f"{self.settings.base_url}{path}"
        last_exec : Exception | None = None

        for attempt in range(self.settings.max_retries + 1):
            try:
                with httpx.Client(timeout=self.settings.timeout_seconds) as client:
                    res = client.request(method, url, **kwargs)
                    if res.status_code >= 400 and attempt < self.settings.max_retries:
                        time.sleep(3 * (attempt + 1))
                        continue
                    return res

            except (httpx.TimeoutException, httpx.ConnectError) as e:
                last_exec = e
                if attempt < self.settings.max_retries:
                    time.sleep(3 * (attempt + 1))
                else:
                    raise
        raise RuntimeError(f"Request failed after retries :{last_exec}")

    def health(self) -> httpx.Response:
        return self._request_with_retry("GET", "/health")

    def analyze(self, payload: dict) -> tuple[httpx.Response, float]:
        start = time.perf_counter()
        res = self._request_with_retry("POST", "/analyze", json=payload)
        latency_ms = (time.perf_counter() - start) * 1000
        return res, latency_ms

    def analyze_with_bad_method(self, payload:dict) -> tuple[httpx.Response, float]:
        start = time.perf_counter()
        res = self._request_with_retry("GET", "/analyze", json=payload)
        latency_ms = (time.perf_counter() - start) * 1000
        return res, latency_ms
    
