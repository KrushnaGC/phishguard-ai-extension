chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
  document.getElementById("url").textContent = tabs[0].url;
});
