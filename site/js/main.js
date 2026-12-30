/* ARAVU — interactions */
(function () {
  "use strict";

  /* ---------- Header state + hero parallax ---------- */
  const header = document.querySelector(".site-header");
  const parallaxImg = document.querySelector("[data-parallax]");
  let ticking = false;

  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(() => {
      const y = window.scrollY;
      header.classList.toggle("scrolled", y > 24);
      if (parallaxImg && y < window.innerHeight * 1.4) {
        parallaxImg.style.transform = "translateY(" + (y * 0.06 - 4) + "%)";
      }
      ticking = false;
    });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Mobile nav ---------- */
  const navToggle = document.getElementById("nav-toggle");
  const nav = document.getElementById("main-nav");

  navToggle.addEventListener("click", () => {
    const open = document.body.classList.toggle("nav-open");
    navToggle.setAttribute("aria-expanded", open ? "true" : "false");
  });

  nav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      document.body.classList.remove("nav-open");
      navToggle.setAttribute("aria-expanded", "false");
    });
  });

  /* ---------- Collection filters ---------- */
  const filters = document.querySelectorAll(".filter");
  const products = document.querySelectorAll(".product");

  filters.forEach((btn) => {
    btn.addEventListener("click", () => {
      filters.forEach((f) => f.classList.remove("is-active"));
      btn.classList.add("is-active");

      const key = btn.dataset.filter;

      products.forEach((p) => {
        const show = key === "all" || p.dataset.cat === key;
        if (show) {
          p.style.display = "";
          // restart the fade-in animation
          p.style.animation = "none";
          void p.offsetWidth;
          p.style.animation = "";
        } else {
          p.style.display = "none";
        }
      });
    });
  });

  /* ---------- Scroll reveal ---------- */
  const revealEls = document.querySelectorAll(".reveal");

  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("is-visible"));
  }

  /* ---------- Enquiry form (front-end demo) ---------- */
  const form = document.getElementById("enquiry-form");
  const success = document.getElementById("form-success");

  form.addEventListener("submit", (e) => {
    e.preventDefault();

    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }

    form.hidden = true;
    success.hidden = false;
  });

  /* ---------- Footer year ---------- */
  document.getElementById("year").textContent = new Date().getFullYear();
})();
