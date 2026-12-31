const API = "http://127.0.0.1:5000/predict";

chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  if (changeInfo.status !== "complete" || !tab.url) return;
  if (!/^https?:\/\//.test(tab.url)) return;

  try {
    const res = await fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: tab.url }),
    });
    if (!res.ok) return;
    const r = await res.json();

    if (r.is_phishing) {
      chrome.action.setBadgeText({ tabId, text: "!" });
      chrome.action.setBadgeBackgroundColor({ tabId, color: "#C9302C" });
      chrome.tabs.sendMessage(tabId, { type: "PHISHGUARD_WARN", score: r.score });
    } else {
      chrome.action.setBadgeText({ tabId, text: "" });
    }
  } catch (e) {
    // API not running or page has no content script: ignore silently
  }
});
