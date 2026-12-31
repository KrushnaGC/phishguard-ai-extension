const API = "http://127.0.0.1:5000/predict";
const $ = (id) => document.getElementById(id);

chrome.tabs.query({ active: true, currentWindow: true }, async (tabs) => {
  const url = tabs[0] && tabs[0].url;
  $("url").textContent = url || "";
  if (!url || !/^https?:\/\//.test(url)) {
    $("verdict").textContent = "Open a website to check it.";
    return;
  }
  try {
    const res = await fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    const r = await res.json();
    if (!res.ok) throw new Error(r.error || "error");

    const label = { low: "Looks safe", medium: "Suspicious", high: "Dangerous" }[r.level];
    $("verdict").textContent = label + " (risk " + r.score + "%)";
    $("verdict").className = r.level;
    (r.reasons.length ? r.reasons : ["No obvious warning signs in the URL"]).forEach((t) => {
      const li = document.createElement("li");
      li.textContent = t;
      $("reasons").appendChild(li);
    });
  } catch (e) {
    $("verdict").textContent = "Cannot reach the PhishGuard server. Is app.py running?";
  }
});
