(() => {
  const canonical = document.querySelector('link[rel="canonical"]');
  if (!canonical || new URL(canonical.href).origin !== location.origin) return;
  if (navigator.globalPrivacyControl || navigator.doNotTrack === "1") return;

  const id = document.currentScript.dataset.measurement;
  const settings = document.querySelector(".analytics-settings");
  const button = settings.querySelector("button");
  const key = "gp-analytics-opt-in-v2";
  const page = { page_location: canonical.href, page_referrer: "", page_title: document.title };
  const project = new URL(canonical.href).pathname.match(/^\/projects\/([^/]+)\/$/);
  const denied = {
    analytics_storage: "denied", ad_storage: "denied",
    ad_user_data: "denied", ad_personalization: "denied"
  };
  let active = false;

  function consentSaved() {
    try { return localStorage.getItem(key) === "yes"; }
    catch { return active; }
  }

  function gtag() { window.dataLayer.push(arguments); }

  function track(name) {
    if (!active) return;
    gtag("event", name, { send_to: id, ...page });
  }

  function viewPage() {
    track("page_view");
    if (project) track("project_view");
  }

  function enable() {
    if (active) return;
    active = true;
    window.dataLayer = window.dataLayer || [];
    gtag("consent", "default", denied);
    gtag("consent", "update", { ...denied, analytics_storage: "granted" });
    gtag("js", new Date());
    gtag("config", id, {
      ...page, send_page_view: false, allow_google_signals: false,
      allow_ad_personalization_signals: false, cookie_domain: "none"
    });
    const script = document.createElement("script");
    script.async = true;
    script.referrerPolicy = "no-referrer";
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.append(script);
    button.textContent = "Turn off Google Analytics";
    viewPage();
  }

  function disable() {
    active = false;
    window["ga-disable-" + id] = true;
    gtag("consent", "update", denied);
    for (const entry of document.cookie.split(";")) {
      const name = entry.split("=")[0].trim();
      if (name === "_ga" || name.startsWith("_ga_")) {
        document.cookie = name + "=; Max-Age=0; Path=/";
        document.cookie = name + "=; Max-Age=0; Path=/; Domain=" + location.hostname;
      }
    }
    location.reload();
  }

  function clickEvent(link) {
    const url = new URL(link.href);
    if (url.protocol === "mailto:" || url.protocol === "tel:") return "contact_click";
    if (url.hostname === "github.com") return "github_click";
    if (url.hostname === "www.linkedin.com" || url.hostname === "linkedin.com") return "linkedin_click";
    if (url.hostname === "dev.to") return "blog_click";
    if (url.origin !== location.origin) return;
    if (url.pathname === "/blogs/") return "blog_click";
    if (url.hash === "#contact") return "contact_click";
    if (url.pathname.endsWith("Resume.pdf")) return "resume_download";
  }

  function click(event) {
    if (!active || (event.type === "auxclick" && event.button !== 1)) return;
    const link = event.target.closest("a[href]");
    if (!link) return;
    const name = clickEvent(link);
    if (name) track(name);
  }

  settings.hidden = false;
  button.addEventListener("click", () => {
    try {
      if (active) localStorage.removeItem(key);
      else localStorage.setItem(key, "yes");
    } catch { /* Consent can still apply to this document. */ }
    if (active) disable();
    else enable();
  });
  document.addEventListener("click", click);
  document.addEventListener("auxclick", click);
  window.addEventListener("storage", event => {
    if (event.key === key || event.key === null) {
      if (consentSaved()) enable();
      else if (active) disable();
    }
  });
  window.addEventListener("pageshow", event => {
    if (!event.persisted) return;
    if (active && !consentSaved()) disable();
    else if (active) viewPage();
    else if (consentSaved()) enable();
  });
  if (consentSaved()) enable();
})();
