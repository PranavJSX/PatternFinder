document.getElementById("scanBtn").addEventListener("click", async () => {
  const statusDiv = document.getElementById("status");
  statusDiv.textContent = "Scanning page for dark patterns...";

  try {
    // 1. Query the active browser tab
    const [tab] = await chrome.tabs.query({
      active: true,
      currentWindow: true,
    });

    // 2. Execute a script in the active tab to extract text and HTML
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

    // 3. Send the extracted data to your FastAPI backend
    const response = await fetch("http://127.0.0.1:8000/analyze", {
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

    // 4. Render the results in your extension popup UI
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
