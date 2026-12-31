chrome.runtime.onMessage.addListener((msg) => {
  if (msg.type !== "PHISHGUARD_WARN") return;
  if (document.getElementById("phishguard-banner")) return;

  const bar = document.createElement("div");
  bar.id = "phishguard-banner";
  bar.style.cssText =
    "position:fixed;top:0;left:0;right:0;z-index:2147483647;background:#C9302C;" +
    "color:#fff;font:600 16px Arial,sans-serif;padding:14px 20px;text-align:center;";
  bar.textContent =
    "PhishGuard AI: this page looks like phishing (risk " + msg.score +
    "%). Do not enter passwords or OTPs.  ";

  const close = document.createElement("button");
  close.textContent = "Dismiss";
  close.style.cssText = "margin-left:12px;padding:4px 10px;cursor:pointer;";
  close.onclick = () => bar.remove();
  bar.appendChild(close);

  document.documentElement.appendChild(bar);
});
