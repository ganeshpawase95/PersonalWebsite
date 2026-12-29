/**
 * Centralized animation system powered by GSAP + ScrollTrigger.
 * Gracefully respects prefers-reduced-motion and touch-only devices.
 */
window.GPMotion = (() => {
  const MOTION = {
    ease: "power3.out",
    easeFast: "power2.out",
    durReveal: 0.72,
    stagger: 0.075,
  };

  function init() {
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const isPointerFine = matchMedia("(hover: hover) and (pointer: fine)").matches;

    initScrollProgress();
    initNavIndicator();

    if (isPointerFine && !reduced) {
      initCursorSpotlight();
      initCardTilt();
      initMagneticButtons();
    }

    if (reduced || !window.gsap) return;

    const gsap = window.gsap;
    const ST = window.ScrollTrigger;
    if (ST) gsap.registerPlugin(ST);

    // Hero above-the-fold staggered entrance (safe: starts visible immediately if GSAP missing)
    const heroItems = document.querySelectorAll("[data-hero-stagger]");
    if (heroItems.length) {
      gsap.from(heroItems, {
        y: 26,
        opacity: 0,
        duration: 0.85,
        stagger: 0.09,
        ease: MOTION.ease,
        clearProps: "transform,opacity",
      });
    }

    if (!ST) return;

    // Scroll-triggered reveal batches (content remains visible even without JS)
    document.querySelectorAll("[data-reveal]").forEach((el) => {
      gsap.from(el, {
        y: 28,
        opacity: 0,
        duration: MOTION.durReveal,
        ease: MOTION.ease,
        clearProps: "transform,opacity",
        scrollTrigger: {
          trigger: el,
          start: "top 88%",
          once: true,
        },
      });
    });

    // Staggered bento/grid groups
    document.querySelectorAll("[data-reveal-group]").forEach((group) => {
      const children = group.querySelectorAll(":scope > *");
      if (!children.length) return;
      gsap.from(children, {
        y: 24,
        opacity: 0,
        duration: 0.65,
        stagger: { amount: Math.min(children.length * 0.06, 0.42) },
        ease: MOTION.ease,
        clearProps: "transform,opacity",
        scrollTrigger: {
          trigger: group,
          start: "top 86%",
          once: true,
        },
      });
    });

    // Experience timeline glowing progress fill
    const timelineWrap = document.querySelector(".timeline-wrap");
    const timelineProgress = document.querySelector(".timeline-progress");
    if (timelineWrap && timelineProgress) {
      gsap.to(timelineProgress, {
        height: "100%",
        ease: "none",
        scrollTrigger: {
          trigger: timelineWrap,
          start: "top 72%",
          end: "bottom 78%",
          scrub: 0.5,
        },
      });
    }

    // Smooth number counter (e.g., 2+)
    document.querySelectorAll("[data-count-to]").forEach((el) => {
      const target = Number(el.dataset.countTo || 0);
      const suffix = el.dataset.countSuffix || "";
      const state = { val: 0 };
      gsap.to(state, {
        val: target,
        duration: 1.25,
        ease: "power2.out",
        onUpdate: () => {
          el.textContent = Math.round(state.val) + suffix;
        },
        scrollTrigger: {
          trigger: el,
          start: "top 90%",
          once: true,
        },
      });
    });
  }

  function initScrollProgress() {
    const bar = document.querySelector(".scroll-progress span");
    if (!bar) return;
    let ticking = false;
    const update = () => {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const pct = max > 0 ? Math.min(100, (window.scrollY / max) * 100) : 0;
      bar.style.width = pct.toFixed(2) + "%";
      ticking = false;
    };
    window.addEventListener(
      "scroll",
      () => {
        if (!ticking) {
          requestAnimationFrame(update);
          ticking = true;
        }
      },
      { passive: true }
    );
    update();
  }

  function initNavIndicator() {
    const nav = document.querySelector(".desktop-nav");
    const indicator = nav?.querySelector(".nav-indicator");
    if (!nav || !indicator) return;

    function moveTo(link) {
      if (!link) {
        indicator.style.opacity = "0";
        return;
      }
      const navRect = nav.getBoundingClientRect();
      const linkRect = link.getBoundingClientRect();
      indicator.style.width = linkRect.width + "px";
      indicator.style.transform = `translateX(${linkRect.left - navRect.left}px)`;
      indicator.style.opacity = "1";
    }

    function syncActive() {
      const active = nav.querySelector("a[aria-current]");
      moveTo(active);
    }

    nav.addEventListener("pointerover", (e) => {
      const link = e.target.closest("a");
      if (link) moveTo(link);
    });
    nav.addEventListener("pointerleave", syncActive);
    window.addEventListener("resize", syncActive, { passive: true });
    document.addEventListener("gp:nav-active", syncActive);
    requestAnimationFrame(syncActive);
  }

  function initCursorSpotlight() {
    const spot = document.querySelector(".cursor-spotlight");
    if (!spot) return;
    let active = false;
    window.addEventListener(
      "pointermove",
      (e) => {
        if (!active) {
          spot.style.opacity = "1";
          active = true;
        }
        spot.style.transform = `translate3d(${e.clientX}px, ${e.clientY}px, 0)`;
      },
      { passive: true }
    );
    document.addEventListener("pointerleave", () => {
      spot.style.opacity = "0";
      active = false;
    });
  }

  function initCardTilt() {
    document.querySelectorAll(".glass-card").forEach((card) => {
      card.addEventListener(
        "pointermove",
        (e) => {
          const rect = card.getBoundingClientRect();
          const x = e.clientX - rect.left;
          const y = e.clientY - rect.top;
          card.style.setProperty("--mx", x + "px");
          card.style.setProperty("--my", y + "px");

          if (card.hasAttribute("data-tilt")) {
            const rx = ((y / rect.height) - 0.5) * -5;
            const ry = ((x / rect.width) - 0.5) * 5;
            card.style.transform = `perspective(900px) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) translateY(-4px)`;
          }
        },
        { passive: true }
      );
      card.addEventListener("pointerleave", () => {
        if (card.hasAttribute("data-tilt")) {
          card.style.transform = "";
        }
      });
    });
  }

  function initMagneticButtons() {
    document.querySelectorAll("[data-magnetic]").forEach((btn) => {
      btn.addEventListener(
        "pointermove",
        (e) => {
          const rect = btn.getBoundingClientRect();
          const dx = (e.clientX - (rect.left + rect.width / 2)) * 0.18;
          const dy = (e.clientY - (rect.top + rect.height / 2)) * 0.18;
          btn.style.transform = `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px)`;
        },
        { passive: true }
      );
      btn.addEventListener("pointerleave", () => {
        btn.style.transform = "";
      });
    });
  }

  return { init };
})();
