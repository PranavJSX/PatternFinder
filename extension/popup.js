document.getElementById("scanBtn").addEventListener("click", async () => {
  const statusDiv = document.getElementById("status");
  statusDiv.textContent = "Scanning page for dark patterns...";

  try {
    // 1. Query the active browser tab
    const [tab] = await chrome.tabs.query({
      active: true,
      currentWindow: true,
    });

    if (!tab?.id) {
      throw new Error("No active browser tab found.");
    }

    // 2. Extract URL, text, and HTML from the active tab
    const injectionResults = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => {
        return {
          url: window.location.href,
          text_snippet: document.body.innerText,
          html_content: document.documentElement.outerHTML,
        };
      },
    });

    const pageData = injectionResults[0].result;

    // 3. Send extracted page data to FastAPI backend
    const response = await fetch("https://patternfinder.onrender.com/analyze", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(pageData),
    });

    if (!response.ok) {
      throw new Error(`Server returned status ${response.status}`);
    }

    const report = await response.json();
    const patterns = report.detected_patterns || [];

    // 4. Inject and run high-visibility highlighting in the page DOM
    await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      args: [patterns],
      func: (detectedPatterns) => {
        // Clean up previous highlights and floating tags
        document
          .querySelectorAll("[data-dp-highlighted='true']")
          .forEach((el) => {
            el.style.outline = "";
            el.style.outlineOffset = "";
            el.style.backgroundColor = "";
            el.style.boxShadow = "";
            el.style.borderRadius = "";
            el.style.padding = "";
            el.removeAttribute("data-dp-highlighted");
            el.removeAttribute("title");
          });
        document
          .querySelectorAll(".dp-floating-badge")
          .forEach((b) => b.remove());

        const findTarget = (pattern) => {
          const selector = pattern?.target_element?.css_selector;
          if (selector && selector !== "body" && selector !== "html") {
            try {
              const direct = document.querySelector(selector);
              if (direct) return direct;
            } catch (_) {}
          }

          const fromExpl = pattern?.explanation?.match(
            /\(Matched text:\s*'([^']+)'/i,
          );
          const needle = (
            fromExpl?.[1] ||
            pattern?.target_element?.text_content ||
            ""
          )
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
            if (rect.width === 0 || rect.height === 0 || rect.height > 450)
              continue;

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
        };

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

          // Render floating badge on document.body so parent overflow:hidden cannot clip it
          const rect = target.getBoundingClientRect();
          const badge = document.createElement("div");
          badge.className = "dp-floating-badge";
          badge.textContent = `⚠ ${pattern.category}`;
          badge.style.cssText = `
            position: absolute;
            top: ${Math.max(4, window.scrollY + rect.top - 24)}px;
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

        // Smoothly scroll to the first highlighted pattern on the page
        if (firstTarget) {
          firstTarget.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      },
    });
    // 5. Keep popup summary minimal without dumping full details
    statusDiv.innerHTML = `
      <h3>Scan Complete!</h3>
      <p><b>Deception Score:</b> ${report.deception_score}/100</p>
      <p><b>Patterns Detected:</b> ${report.summary.total_patterns_detected}</p>
    `;
  } catch (error) {
    console.error(error);
    statusDiv.textContent = "Error: Failed to connect to backend or scan page.";
  }
});
