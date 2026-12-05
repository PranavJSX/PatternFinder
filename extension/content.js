const MIN_PATTERNS_TO_HIGHLIGHT = 2; // Strictly more than 2 => length > 2
const SCAN_DEBOUNCE_MS = 1800;

// Lightweight local cues that indicate shopping / urgency / upsell pages
const SHOPPING_CUES = [
  "add to cart",
  "buy now",
  "limited time",
  "order within",
  "protection plan",
  "extended warranty",
  "checkout",
  "in stock",
  "only 1 left",
  "only 2 left",
  "hurry",
  "flash sale",
  "save extra",
  "subscribe & save",
  "no cost emi",
];

function hasPreScanSignals(text) {
  const low = text.toLowerCase();
  const hasCue = SHOPPING_CUES.some((cue) => low.includes(cue));
  const hasCheckbox =
    document.querySelectorAll("input[type='checkbox']").length > 0;
  const hasCurrencyOrPrice = /(₹|\$|€|£)\s?\d/.test(text);

  // Require either a strong shopping/urgency cue, or both price + checkbox/cart context
  return (
    hasCue || (hasCurrencyOrPrice && (hasCheckbox || low.includes("cart")))
  );
}

function clearPatternHighlights() {
  document.querySelectorAll("[data-dp-highlighted='true']").forEach((el) => {
    el.style.outline = "";
    el.style.outlineOffset = "";
    el.style.backgroundColor = "";
    el.style.boxShadow = "";
    el.style.borderRadius = "";
    el.style.padding = "";
    el.removeAttribute("data-dp-highlighted");
    el.removeAttribute("title");
  });
  document.querySelectorAll(".dp-floating-badge").forEach((b) => b.remove());
}

function findTarget(pattern) {
  const selector = pattern?.target_element?.css_selector;
  if (selector && selector !== "body" && selector !== "html") {
    try {
      const direct = document.querySelector(selector);
      if (direct) return direct;
    } catch (_) {}
  }

  const fromExpl = pattern?.explanation?.match(/\(Matched text:\s*'([^']+)'/i);
  const needle = (fromExpl?.[1] || pattern?.target_element?.text_content || "")
    .trim()
    .toLowerCase();

  if (!needle || needle.length < 4) return null;

  const candidates = Array.from(
    document.querySelectorAll(
      "span, p, label, div, li, button, a, h1, h2, h3, h4",
    ),
  );

  let best = null;
  for (const el of candidates) {
    const rect = el.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0 || rect.height > 450) continue;

    const txt = (el.innerText || el.textContent || "")
      .replace(/\s+/g, " ")
      .trim()
      .toLowerCase();
    if (!txt.includes(needle)) continue;

    if (!best || txt.length < (best.innerText || "").trim().length) {
      best = el;
    }
  }
  return best;
}

function applyHighlights(detectedPatterns, { autoScroll = false } = {}) {
  clearPatternHighlights();

  let firstTarget = null;
  detectedPatterns.forEach((pattern, idx) => {
    const target = findTarget(pattern);
    if (!target) return;
    if (!firstTarget) firstTarget = target;

    const isHigh = pattern.severity === "High";
    const borderColor = isHigh ? "#ff1744" : "#ff9100";
    const bgTint = isHigh
      ? "rgba(255, 23, 68, 0.22)"
      : "rgba(255, 145, 0, 0.24)";

    target.setAttribute("data-dp-highlighted", "true");
    target.style.backgroundColor = bgTint;
    target.style.boxShadow = `0 0 0 3px ${borderColor}, 0 4px 14px rgba(0, 0, 0, 0.25)`;
    target.style.borderRadius = "4px";
    target.style.padding = "2px 4px";
    target.title = `[${idx + 1}] ${pattern.category} (${pattern.severity}) - ${pattern.explanation}`;

    const rect = target.getBoundingClientRect();
    const badge = document.createElement("div");
    badge.className = "dp-floating-badge";
    badge.textContent = `⚠ ${pattern.category}`;
    badge.style.cssText = `
      position: absolute;
      top: ${Math.max(4, window.scrollY + rect.top - 22)}px;
      left: ${Math.max(4, window.scrollX + rect.left)}px;
      padding: 2px 8px;
      font-family: system-ui, -apple-system, sans-serif;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.2px;
      color: #ffffff;
      background: ${borderColor};
      border: 1px solid #ffffff;
      border-radius: 4px;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35);
      pointer-events: none;
      z-index: 2147483647;
    `;
    document.body.appendChild(badge);
  });

  if (autoScroll && firstTarget) {
    firstTarget.scrollIntoView({ behavior: "smooth", block: "center" });
  }
}

const scannedUrls = new Set();
let debounceTimer = null;

async function runAutoScan() {
  const currentUrl = window.location.href;
  if (!currentUrl.startsWith("http") || scannedUrls.has(currentUrl)) return;

  const bodyText = document.body?.innerText || "";
  if (!bodyText.trim() || !hasPreScanSignals(bodyText)) {
    clearPatternHighlights();
    return;
  }

  scannedUrls.add(currentUrl);

  // Only send full HTML when checkboxes exist for pre-checked DOM inspection
  const hasCheckboxes =
    document.querySelectorAll("input[type='checkbox']").length > 0;
  const payload = {
    url: currentUrl,
    text_snippet: bodyText.slice(0, 40000),
    html_content: hasCheckboxes
      ? (document.documentElement?.outerHTML || "").slice(0, 1500000)
      : "",
  };

  chrome.runtime.sendMessage({ type: "ANALYZE_PAGE", payload }, (res) => {
    if (chrome.runtime.lastError || !res?.ok) {
      scannedUrls.delete(currentUrl); // Allow retry if backend was temporarily busy
      return;
    }

    const report = res.data;
    const patterns = report?.detected_patterns || [];

    chrome.storage.local.set({ [currentUrl]: report });

    // Highlight only when strictly more than 2 patterns are detected
    if (patterns.length > MIN_PATTERNS_TO_HIGHLIGHT) {
      applyHighlights(patterns, { autoScroll: false });
    } else {
      clearPatternHighlights();
    }
  });
}

function scheduleAutoScan() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(runAutoScan, SCAN_DEBOUNCE_MS);
}

scheduleAutoScan();

const origPushState = history.pushState;
history.pushState = function (...args) {
  origPushState.apply(this, args);
  scheduleAutoScan();
};
window.addEventListener("popstate", scheduleAutoScan);
window.addEventListener("hashchange", scheduleAutoScan);
