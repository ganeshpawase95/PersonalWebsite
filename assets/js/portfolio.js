(() => {
  const root = document.documentElement;
  const header = document.querySelector(".site-header");
  const themeBtn = document.querySelector(".theme-toggle");
  const menuBtn = document.querySelector(".menu-toggle");
  const mobileNav = document.querySelector(".mobile-nav");
  const preloader = document.querySelector(".preloader");
  const toast = document.querySelector(".toast");

  /* ===== Toast helper ===== */
  let toastTimer = 0;
  function showToast(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("is-visible"), 2600);
  }

  /* ===== Preloader (once per session, zero artificial delay) ===== */
  if (preloader) {
    let seen = false;
    try {
      seen = sessionStorage.getItem("gp-preloader-seen") === "1";
    } catch {
      seen = true;
    }
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (seen || reduced) {
      preloader.remove();
    } else {
      try {
        sessionStorage.setItem("gp-preloader-seen", "1");
      } catch {
        // Ignore storage restrictions.
      }
      const dismiss = () => {
        preloader.classList.add("is-done");
        setTimeout(() => preloader.remove(), 600);
      };
      if (document.readyState === "complete") {
        setTimeout(dismiss, 450);
      } else {
        window.addEventListener("load", () => setTimeout(dismiss, 350), { once: true });
        setTimeout(dismiss, 1800);
      }
    }
  }

  /* ===== Scroll-aware header ===== */
  if (header) {
    const syncHeader = () => header.classList.toggle("is-scrolled", window.scrollY > 24);
    window.addEventListener("scroll", syncHeader, { passive: true });
    syncHeader();
  }

  /* ===== Theme switch ===== */
  function syncThemeMeta() {
    const dark = root.dataset.theme !== "light";
    if (themeBtn) {
      const label = dark ? "Switch to light theme" : "Switch to dark theme";
      themeBtn.setAttribute("aria-label", label);
      themeBtn.title = label;
    }
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = dark ? "#080810" : "#F7F7FC";
  }
  syncThemeMeta();

  themeBtn?.addEventListener("click", () => {
    const next = root.dataset.theme === "light" ? "dark" : "light";
    root.dataset.theme = next;
    syncThemeMeta();
    try {
      localStorage.setItem("gp-theme", next);
    } catch {
      // Theme still switches in memory.
    }
    document.dispatchEvent(new CustomEvent("gp:theme-change", { detail: { theme: next } }));
  });

  /* ===== Accessible mobile overlay nav ===== */
  function setMenu(open) {
    if (!menuBtn || !mobileNav) return;
    if (open) updateActiveNav();
    mobileNav.classList.toggle("is-open", open);
    mobileNav.setAttribute("aria-hidden", String(!open));
    menuBtn.setAttribute("aria-expanded", String(open));
    menuBtn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    document.body.style.overflow = open ? "hidden" : "";
  }
  menuBtn?.addEventListener("click", () => {
    const opening = menuBtn.getAttribute("aria-expanded") !== "true";
    setMenu(opening);
    if (opening) mobileNav?.querySelector("a")?.focus();
  });
  mobileNav?.addEventListener("click", (e) => {
    if (e.target.closest("a")) setMenu(false);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && mobileNav?.classList.contains("is-open")) {
      setMenu(false);
      menuBtn?.focus();
    }
  });
  matchMedia("(min-width: 1025px)").addEventListener("change", (e) => {
    if (e.matches) setMenu(false);
  });

  /* ===== Scroll spy for desktop & mobile nav ===== */
  const desktopNav = document.querySelector(".desktop-nav");
  const mobileNavLinks = document.querySelector(".mobile-nav-links");
  const sections = Array.from(document.querySelectorAll("main section[id]"));
  let updateActiveNav = () => {};
  if ((desktopNav || mobileNavLinks) && sections.length) {
    let scheduled = false;
    updateActiveNav = function () {
      const atBottom = Math.ceil(window.scrollY + window.innerHeight) >= document.documentElement.scrollHeight - 4;
      const current = atBottom
        ? sections.at(-1)
        : sections.filter((s) => s.getBoundingClientRect().top <= 160).at(-1) || sections[0];
      let desktopChanged = false;
      for (const container of [desktopNav, mobileNavLinks]) {
        if (!container) continue;
        container.querySelectorAll("a").forEach((a) => {
          if (!a.hash) return;
          const isMatch = a.hash === "#" + current.id;
          if (isMatch && !a.hasAttribute("aria-current")) {
            a.setAttribute("aria-current", "location");
            if (container === desktopNav) desktopChanged = true;
          } else if (!isMatch && a.hasAttribute("aria-current")) {
            a.removeAttribute("aria-current");
            if (container === desktopNav) desktopChanged = true;
          }
        });
      }
      if (desktopChanged) document.dispatchEvent(new CustomEvent("gp:nav-active"));
      scheduled = false;
    };
    window.addEventListener(
      "scroll",
      () => {
        if (!scheduled) {
          requestAnimationFrame(updateActiveNav);
          scheduled = true;
        }
      },
      { passive: true }
    );
    updateActiveNav();
  }

  /* ===== Project category filtering ===== */
  document.querySelectorAll(".gallery").forEach((gallery) => {
    const bar = gallery.querySelector(".filter-bar");
    const status = gallery.querySelector('[role="status"]');
    const cards = gallery.querySelectorAll("[data-category]");
    if (!bar) return;
    bar.hidden = false;

    bar.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-filter]");
      if (!btn) return;
      const group = btn.dataset.filter;
      let count = 0;
      const shown = [];
      cards.forEach((card) => {
        const match = group === "All" || card.dataset.category === group;
        card.hidden = !match;
        if (match) {
          count++;
          shown.push(card);
        }
      });
      bar.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      if (status) status.textContent = `${count} project${count === 1 ? "" : "s"} shown`;
      if (window.gsap && !matchMedia("(prefers-reduced-motion: reduce)").matches && shown.length) {
        window.gsap.fromTo(
          shown,
          { opacity: 0, y: 16, scale: 0.98 },
          { opacity: 1, y: 0, scale: 1, duration: 0.38, stagger: 0.04, ease: "power2.out", clearProps: "transform,opacity" }
        );
      }
    });
  });

  /* ===== Architecture diagram tabs & interactive node inspector ===== */
  const archSection = document.querySelector("[data-architecture]");
  if (archSection) {
    const tabs = archSection.querySelectorAll("[role='tab']");
    const panels = archSection.querySelectorAll("[role='tabpanel']");
    tabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const targetId = tab.getAttribute("aria-controls");
        tabs.forEach((t) => t.setAttribute("aria-selected", String(t === tab)));
        panels.forEach((p) => {
          p.hidden = p.id !== targetId;
        });
      });
    });

    archSection.querySelectorAll(".arch-panel").forEach((panel) => {
      const nodes = panel.querySelectorAll(".arch-node");
      const titleOut = panel.querySelector("[data-arch-title]");
      const descOut = panel.querySelector("[data-arch-desc]");
      nodes.forEach((node) => {
        const activate = () => {
          nodes.forEach((n) => n.classList.remove("is-active"));
          node.classList.add("is-active");
          if (titleOut) titleOut.textContent = node.dataset.nodeTitle || "";
          if (descOut) descOut.textContent = node.dataset.nodeDetail || "";
        };
        node.addEventListener("click", activate);
        node.addEventListener("pointerenter", activate);
      });
    });
  }

  /* ===== Blog search & filter ===== */
  const blogSearch = document.querySelector("[data-blog-search]");
  const blogCards = document.querySelectorAll("[data-blog-card]");
  const blogStatus = document.querySelector("[data-blog-status]");
  if (blogSearch && blogCards.length) {
    let activeCat = "All";
    const filterBlogs = () => {
      const q = blogSearch.value.trim().toLowerCase();
      let shown = 0;
      blogCards.forEach((card) => {
        const text = (card.dataset.blogSearchText || "").toLowerCase();
        const cat = card.dataset.blogCat || "";
        const match = (activeCat === "All" || cat === activeCat) && (!q || text.includes(q));
        card.hidden = !match;
        if (match) shown++;
      });
      if (blogStatus) blogStatus.textContent = `${shown} article${shown === 1 ? "" : "s"} shown`;
    };
    blogSearch.addEventListener("input", filterBlogs);
    document.querySelectorAll("[data-blog-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeCat = btn.dataset.blogFilter || "All";
        document.querySelectorAll("[data-blog-filter]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        filterBlogs();
      });
    });
  }

  /* ===== Copy email ===== */
  document.querySelectorAll("[data-copy-email]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const email = btn.dataset.copyEmail || "itsganeshpawase@gmail.com";
      try {
        await navigator.clipboard.writeText(email);
        showToast("Email copied to clipboard");
      } catch {
        showToast("Email: " + email);
      }
    });
  });

  /* ===== Real Netlify Forms submission (zero fake success!) ===== */
  const contactForm = document.querySelector("[data-contact-form]");
  if (contactForm) {
    const statusEl = contactForm.querySelector(".form-status");
    const submitBtn = contactForm.querySelector("button[type='submit']");

    contactForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!contactForm.reportValidity()) return;

      const formData = new FormData(contactForm);
      const body = new URLSearchParams(formData).toString();
      if (submitBtn) submitBtn.disabled = true;
      if (statusEl) {
        statusEl.className = "form-status";
        statusEl.textContent = "Sending message...";
      }

      try {
        const res = await fetch("/", {
          method: "POST",
          headers: { "Content-Type": "application/x-www-form-urlencoded" },
          body,
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        contactForm.reset();
        if (statusEl) {
          statusEl.className = "form-status is-ok";
          statusEl.textContent = "Thank you — your message has been submitted.";
        }
        showToast("Message sent successfully");
      } catch {
        if (statusEl) {
          statusEl.className = "form-status is-error";
          statusEl.textContent =
            "Form submission requires the live Netlify site. Please email itsganeshpawase@gmail.com directly.";
        }
      } finally {
        if (submitBtn) submitBtn.disabled = false;
      }
    });
  }

  /* ===== Back to top ===== */
  document.querySelector(".back-to-top")?.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  });

  /* ===== Dynamic copyright year ===== */
  document.querySelectorAll("[data-year]").forEach((el) => {
    el.textContent = String(new Date().getFullYear());
  });

  /* ===== Initialize Motion system ===== */
  window.GPMotion?.init();

  /* ===== Lazy-load Three.js Hero Scene after first paint ===== */
  const heroStage = document.querySelector(".hero-stage");
  const heroCanvas = document.getElementById("hero-canvas");
  if (heroStage && heroCanvas && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const loadScene = () => {
      import("./hero-scene.js")
        .then((mod) => mod.initHeroScene(heroStage, heroCanvas))
        .catch(() => {
          // CSS 3D fallback remains active.
        });
    };
    if ("requestIdleCallback" in window) {
      requestIdleCallback(loadScene, { timeout: 900 });
    } else {
      setTimeout(loadScene, 220);
    }
  }
})();
