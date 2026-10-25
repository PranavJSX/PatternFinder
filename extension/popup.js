document.getElementById('scanBtn').addEventListener('click', async () => {
  const resultDiv = document.getElementById('result');
  resultDiv.style.display = 'block';
  resultDiv.innerHTML = "Analyzing page...";

  try {
    // 1. Get the active browser tab URL and execute a script to pull text
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    // Extract innerText from the page body
    const [{ result: pageText }] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => document.body.innerText.substring(0, 3000) // limit snippet size for demo
    });

    // 2. Send the extracted text to your FastAPI backend
    const response = await fetch('http://127.0.0.1:8000/analyze', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        url: tab.url,
        text_snippet: pageText
      })
    });

    if (!response.ok) {
      throw new Error("Server error or backend offline.");
    }

    const data = await response.json();

    // 3. Render the detection results
    if (data.is_dark_pattern) {
      resultDiv.style.background = "#fee2e2"; // soft red
      resultDiv.style.color = "#991b1b";
      resultDiv.innerHTML = `<strong>⚠️ ${data.pattern_type}</strong><br>${data.explanation}`;
    } else {
      resultDiv.style.background = "#dcfce7"; // soft green
      resultDiv.style.color = "#166534";
      resultDiv.innerHTML = `<strong>✅ Safe</strong><br>${data.explanation}`;
    }

  } catch (err) {
    resultDiv.style.background = "#fee2e2";
    resultDiv.style.color = "#991b1b";
    resultDiv.innerHTML = `Error: ${err.message}. Is your FastAPI server running?`;
  }
});