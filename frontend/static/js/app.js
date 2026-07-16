document.addEventListener("DOMContentLoaded", () => {
  const analyzeBtn = document.getElementById("analyzeBtn");
  const inputText = document.getElementById("inputText");
  const output = document.getElementById("output");

  analyzeBtn.addEventListener("click", async () => {
    const text = inputText.value.trim();
    if (!text) {
      output.textContent = "⚠️ Please enter some text.";
      return;
    }

    try {
      const response = await fetch("http://127.0.0.1:8000/analyze_text", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text })
      });

      const data = await response.json();
      output.textContent = JSON.stringify(data, null, 2);
    } catch (err) {
      output.textContent = "❌ Error: " + err.message;
    }
  });
});
