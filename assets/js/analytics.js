(() => {
  const id = document.currentScript.dataset.measurement;
  const button = document.querySelector(".analytics-choice");
  const key = "gp-analytics-consent";
  let allowed = false;
  try {
    allowed = localStorage.getItem(key) === "yes";
  } catch {
    // A visitor can still opt in for the current page.
  }

  function enable() {
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    gtag("js", new Date());
    gtag("config", id, { allow_google_signals: false, allow_ad_personalization_signals: false });
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.append(script);
    button.textContent = "Turn off Google Analytics";
  }

  button.hidden = false;
  if (allowed) enable();
  button.addEventListener("click", () => {
    allowed = !allowed;
    try {
      if (allowed) localStorage.setItem(key, "yes");
      else localStorage.removeItem(key);
    } catch { /* Storage is optional. */ }
    if (allowed) {
      enable();
    } else {
      window["ga-disable-" + id] = true;
      location.reload();
    }
  });
})();
