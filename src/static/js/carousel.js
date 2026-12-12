/* Lightweight, accessible carousel: one active slide at a time, looping,
   keyboard/swipe controls and pause-on-hover autoplay. */
(function () {
  "use strict";

  const reduceMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;
  const SWIPE_THRESHOLD = 42;

  function setupCarousel(root) {
    const slides = Array.from(root.querySelectorAll("[data-slide]"));
    if (!slides.length) return;

    const dots = Array.from(root.querySelectorAll("[data-carousel-dot]"));
    const prevButton = root.querySelector("[data-carousel-prev]");
    const nextButton = root.querySelector("[data-carousel-next]");
    const counter = root.querySelector("[data-carousel-current]");
    const progress = root.querySelector("[data-carousel-progress]");
    const autoplayDelay = Number.parseInt(root.dataset.autoplay || "0", 10);

    if (counter) counter.setAttribute("aria-live", "polite");

    if (slides.length < 2) {
      root.classList.add("is-single");
      dots.forEach((dot) => dot.remove());
      if (prevButton) prevButton.hidden = true;
      if (nextButton) nextButton.hidden = true;
      if (progress) progress.style.width = "100%";
      return;
    }

    let index = slides.findIndex((slide) =>
      slide.classList.contains("is-active")
    );
    if (index < 0) index = 0;

    let timer = null;
    let paused = false;

    const render = (nextIndex, restartTimer) => {
      const total = slides.length;
      index = ((nextIndex % total) + total) % total;

      slides.forEach((slide, slideIndex) => {
        const active = slideIndex === index;
        slide.classList.toggle("is-active", active);
        if (active) {
          slide.removeAttribute("aria-hidden");
        } else {
          slide.setAttribute("aria-hidden", "true");
        }
      });

      dots.forEach((dot, dotIndex) => {
        const active = dotIndex === index;
        dot.classList.toggle("is-active", active);
        if (active) {
          dot.setAttribute("aria-current", "true");
        } else {
          dot.removeAttribute("aria-current");
        }
      });

      if (counter) counter.textContent = String(index + 1);

      if (progress) {
        progress.style.width = `${((index + 1) / total) * 100}%`;
      }

      if (restartTimer) restart();
    };

    const stop = () => {
      if (timer) {
        window.clearInterval(timer);
        timer = null;
      }
    };

    const restart = () => {
      stop();
      if (!autoplayDelay || autoplayDelay <= 0 || paused || reduceMotion) return;
      timer = window.setInterval(() => render(index + 1, false), autoplayDelay);
    };

    const pause = () => {
      paused = true;
      stop();
    };

    const resume = () => {
      paused = false;
      restart();
    };

    const go = (nextIndex) => render(nextIndex, true);

    if (prevButton) {
      prevButton.addEventListener("click", () => go(index - 1));
    }

    if (nextButton) {
      nextButton.addEventListener("click", () => go(index + 1));
    }

    dots.forEach((dot) => {
      dot.addEventListener("click", () => {
        const target = Number.parseInt(dot.dataset.carouselDot || "", 10);
        if (Number.isFinite(target)) go(target);
      });
    });

    root.addEventListener("pointerenter", pause);
    root.addEventListener("pointerleave", resume);
    root.addEventListener("focusin", pause);
    root.addEventListener("focusout", (event) => {
      if (!root.contains(event.relatedTarget)) resume();
    });

    root.addEventListener("keydown", (event) => {
      if (event.key === "ArrowLeft") {
        event.preventDefault();
        go(index - 1);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        go(index + 1);
      }
    });

    let startX = 0;
    let startY = 0;
    let tracking = false;

    root.addEventListener(
      "pointerdown",
      (event) => {
        if (event.pointerType === "mouse") return;
        startX = event.clientX;
        startY = event.clientY;
        tracking = true;
      },
      { passive: true }
    );

    root.addEventListener(
      "pointerup",
      (event) => {
        if (!tracking) return;
        tracking = false;
        const deltaX = event.clientX - startX;
        const deltaY = event.clientY - startY;
        if (
          Math.abs(deltaX) > SWIPE_THRESHOLD &&
          Math.abs(deltaX) > Math.abs(deltaY)
        ) {
          go(deltaX < 0 ? index + 1 : index - 1);
        }
      },
      { passive: true }
    );

    root.addEventListener("pointercancel", () => {
      tracking = false;
    });

    document.addEventListener("visibilitychange", () => {
      if (document.hidden) {
        pause();
      } else {
        resume();
      }
    });

    render(index, false);
    restart();
  }

  function boot() {
    document
      .querySelectorAll("[data-carousel]")
      .forEach((carousel) => setupCarousel(carousel));
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }
})();
