/**
 * static/js/main.js – Global JavaScript Initialisation
 * ======================================================
 * Phase 1 contains only structural placeholder code.
 * No application logic, no API calls.
 *
 * Purpose:
 *   - Confirm the JS bundle loads correctly
 *   - Provide named init functions that future phases can populate
 *   - Demonstrate the intended module pattern
 */

"use strict";

/* ==========================================================================
   App namespace
   ========================================================================== */
const GraniteStudyApp = {

  /**
   * init()
   * ------
   * Called once the DOM is fully loaded.
   * Delegates to individual feature initialisers.
   */
  init() {
    this.initNavbar();
    this.initTooltips();
    this.initScrollReveal();
    console.info("[GraniteStudyApp] Initialised — Phase 1 skeleton.");
  },

  /* --------------------------------------------------------------------
     Navbar
     -------------------------------------------------------------------- */
  initNavbar() {
    // Placeholder: highlight active nav link based on current URL path.
    // Bootstrap handles collapse; extended behaviour added in future phases.
    const currentPath = window.location.pathname;
    document.querySelectorAll(".navbar-nav .nav-link").forEach((link) => {
      if (link.getAttribute("href") === currentPath) {
        link.classList.add("active");
      }
    });
  },

  /* --------------------------------------------------------------------
     Bootstrap Tooltips
     -------------------------------------------------------------------- */
  initTooltips() {
    // Activate Bootstrap 5 tooltips on any element that declares
    // data-bs-toggle="tooltip".
    const tooltipTriggerList = [].slice.call(
      document.querySelectorAll('[data-bs-toggle="tooltip"]')
    );
    tooltipTriggerList.forEach((el) => {
      new bootstrap.Tooltip(el);
    });
  },

  /* --------------------------------------------------------------------
     Scroll-reveal placeholder
     -------------------------------------------------------------------- */
  initScrollReveal() {
    // Placeholder for future scroll-triggered animations.
    // In Phase 2+ this can be wired to Intersection Observer or a library.
  },

};

/* ==========================================================================
   Boot on DOMContentLoaded
   ========================================================================== */
document.addEventListener("DOMContentLoaded", () => {
  GraniteStudyApp.init();
});
