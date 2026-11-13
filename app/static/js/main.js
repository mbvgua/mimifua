/* MimiFua site interactions: header, mobile menu, reveals, counters, flashes,
   password fields and the FAQ search/filter combo. */
(function () {
  "use strict";

  const prefersReducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;
  const focusableSelector =
    'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

  /* ------------------------------------------------------------------ */
  /* Sticky header shadow                                               */
  /* ------------------------------------------------------------------ */
  function initHeader() {
    const header = document.querySelector("[data-site-header]");
    if (!header) return;

    let ticking = false;

    const update = () => {
      header.classList.toggle("is-scrolled", window.scrollY > 8);
      ticking = false;
    };

    update();
    window.addEventListener(
      "scroll",
      () => {
        if (ticking) return;
        ticking = true;
        window.requestAnimationFrame(update);
      },
      { passive: true }
    );
  }

  /* ------------------------------------------------------------------ */
  /* Mobile menu                                                        */
  /* ------------------------------------------------------------------ */
  function initMobileMenu() {
    const menu = document.querySelector("[data-mobile-menu]");
    const toggle = document.querySelector("[data-menu-toggle]");
    if (!menu || !toggle) return;

    const panel = menu.querySelector(".mobile-menu__panel");
    const closers = menu.querySelectorAll("[data-menu-close]");
    const links = menu.querySelectorAll(".mobile-menu__link");
    let lastFocused = null;

    const isOpen = () => menu.classList.contains("is-open");

    const open = () => {
      lastFocused = document.activeElement;
      menu.classList.add("is-open");
      menu.removeAttribute("inert");
      menu.setAttribute("aria-hidden", "false");
      toggle.setAttribute("aria-expanded", "true");
      toggle.setAttribute("aria-label", "Close menu");
      document.body.classList.add("is-locked");

      const first = panel ? panel.querySelector(focusableSelector) : null;
      if (first) {
        window.setTimeout(() => first.focus(), 120);
      }
    };

    const close = (restoreFocus = true) => {
      if (!isOpen()) return;
      menu.classList.remove("is-open");
      menu.setAttribute("aria-hidden", "true");
      menu.setAttribute("inert", "");
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-label", "Open menu");
      document.body.classList.remove("is-locked");

      if (restoreFocus) {
        const target = lastFocused && lastFocused.focus ? lastFocused : toggle;
        target.focus();
      }
    };

    toggle.addEventListener("click", () => {
      if (isOpen()) {
        close();
      } else {
        open();
      }
    });

    closers.forEach((element) => {
      element.addEventListener("click", () => close());
    });

    links.forEach((link) => {
      link.addEventListener("click", () => close(false));
    });

    document.addEventListener("keydown", (event) => {
      if (!isOpen()) return;

      if (event.key === "Escape") {
        event.preventDefault();
        close();
        return;
      }

      if (event.key !== "Tab" || !panel) return;

      const focusable = Array.from(
        panel.querySelectorAll(focusableSelector)
      ).filter((element) => element.offsetParent !== null);
      if (!focusable.length) return;

      const first = focusable[0];
      const last = focusable[focusable.length - 1];

      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    });

    const desktop = window.matchMedia("(min-width: 1081px)");
    const handleChange = (event) => {
      if (event.matches) close(false);
    };

    if (desktop.addEventListener) {
      desktop.addEventListener("change", handleChange);
    } else {
      desktop.addListener(handleChange);
    }
  }

  /* ------------------------------------------------------------------ */
  /* Reveal on scroll                                                   */
  /* ------------------------------------------------------------------ */
  function initReveals() {
    const items = document.querySelectorAll("[data-reveal]");
    if (!items.length) return;

    if (prefersReducedMotion || !("IntersectionObserver" in window)) {
      items.forEach((item) => item.classList.add("is-revealed"));
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const delay = Number(entry.target.dataset.revealDelay || 0);
          window.setTimeout(() => {
            entry.target.classList.add("is-revealed");
          }, delay);
          observer.unobserve(entry.target);
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.12 }
    );

    items.forEach((item) => observer.observe(item));
  }

  /* ------------------------------------------------------------------ */
  /* Animated statistics                                                */
  /* ------------------------------------------------------------------ */
  function initCounters() {
    const counters = document.querySelectorAll("[data-count-to]");
    if (!counters.length) return;

    const format = (value, decimals) =>
      new Intl.NumberFormat("en-KE", {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals,
      }).format(value);

    const run = (element) => {
      const target = Number(element.dataset.countTo);
      if (!Number.isFinite(target)) return;
      const decimals = Number(element.dataset.decimals || 0);

      if (prefersReducedMotion) {
        element.textContent = format(target, decimals);
        return;
      }

      const duration = 1400;
      const start = performance.now();

      const tick = (now) => {
        const progress = Math.min((now - start) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        element.textContent = format(target * eased, decimals);
        if (progress < 1) {
          window.requestAnimationFrame(tick);
        } else {
          element.textContent = format(target, decimals);
        }
      };

      window.requestAnimationFrame(tick);
    };

    if (!("IntersectionObserver" in window)) {
      counters.forEach(run);
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          run(entry.target);
          observer.unobserve(entry.target);
        });
      },
      { threshold: 0.4 }
    );

    counters.forEach((counter) => observer.observe(counter));
  }

  /* ------------------------------------------------------------------ */
  /* Flash messages                                                     */
  /* ------------------------------------------------------------------ */
  function initFlashes() {
    const flashes = document.querySelectorAll("[data-flash]");
    if (!flashes.length) return;

    const dismiss = (flash) => {
      if (!flash || flash.classList.contains("is-leaving")) return;
      flash.classList.add("is-leaving");
      window.setTimeout(() => {
        const stack = flash.parentElement;
        flash.remove();
        if (stack && !stack.querySelector("[data-flash]")) {
          stack.remove();
        }
      }, 300);
    };

    flashes.forEach((flash) => {
      const close = flash.querySelector("[data-dismiss-flash]");
      if (close) {
        close.addEventListener("click", () => dismiss(flash));
      }
      window.setTimeout(() => dismiss(flash), 7000);
    });
  }

  /* ------------------------------------------------------------------ */
  /* Password visibility                                                */
  /* ------------------------------------------------------------------ */
  function initPasswordToggles() {
    const toggles = document.querySelectorAll("[data-password-toggle]");
    if (!toggles.length) return;

    toggles.forEach((button) => {
      const field = button.closest(".password-field");
      const input = field ? field.querySelector("input") : null;
      const show = button.querySelector("[data-eye-show]");
      const hide = button.querySelector("[data-eye-hide]");
      if (!input) return;

      button.setAttribute("aria-pressed", "false");

      button.addEventListener("click", () => {
        const visible = input.type === "text";
        input.type = visible ? "password" : "text";
        button.setAttribute(
          "aria-label",
          visible ? "Show password" : "Hide password"
        );
        button.setAttribute("aria-pressed", visible ? "false" : "true");
        if (show && hide) {
          show.hidden = !visible;
          hide.hidden = visible;
        }
      });
    });
  }

  /* ------------------------------------------------------------------ */
  /* FAQ search + category filter                                       */
  /* ------------------------------------------------------------------ */
  function initFaqTools() {
    const search = document.querySelector("[data-faq-search]");
    const filters = document.querySelector("[data-faq-filters]");
    const list = document.querySelector("[data-faq-list]");
    const empty = document.querySelector("[data-faq-empty]");
    if (!list) return;

    const items = Array.from(list.querySelectorAll("[data-faq-item]"));
    const buttons = filters
      ? Array.from(filters.querySelectorAll("[data-faq-filter]"))
      : [];
    const clear = document.querySelector("[data-faq-clear]");
    let category = "All";

    const apply = () => {
      const term = search ? search.value.trim().toLowerCase() : "";
      let visible = 0;

      items.forEach((item) => {
        const haystack = item.textContent.toLowerCase();
        const matchesTerm = !term || haystack.includes(term);
        const matchesCategory =
          category === "All" || item.dataset.category === category;
        const show = matchesTerm && matchesCategory;
        item.classList.toggle("is-hidden", !show);
        if (show) visible += 1;
      });

      if (empty) empty.hidden = visible !== 0;
    };

    if (search) {
      const field = search.closest(".faq-search");
      const sync = () => {
        if (field) field.classList.toggle("has-value", search.value.length > 0);
        apply();
      };

      search.addEventListener("input", sync);
      search.addEventListener("search", sync);
      sync();
    }

    if (clear && search) {
      clear.addEventListener("click", () => {
        search.value = "";
        search.dispatchEvent(new Event("input"));
        search.focus();
      });
    }

    buttons.forEach((button) => {
      button.addEventListener("click", () => {
        category = button.dataset.faqFilter || "All";
        buttons.forEach((other) => {
          const active = other === button;
          other.classList.toggle("is-active", active);
          other.setAttribute("aria-pressed", active ? "true" : "false");
        });
        apply();
      });
    });

    apply();
  }

  /* ------------------------------------------------------------------ */
  /* Boot                                                               */
  /* ------------------------------------------------------------------ */
  function boot() {
    initHeader();
    initMobileMenu();
    initReveals();
    initCounters();
    initFlashes();
    initPasswordToggles();
    initFaqTools();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }
})();
