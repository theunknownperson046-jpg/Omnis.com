(function () {
  "use strict";

  // 4-dot PIN indicator + keypad helper for login form
  const pinForm = document.querySelector("[data-omnis-login-form]");
  if (pinForm) {
    const passwordInput = pinForm.querySelector('input[name="password"]');
    const loginInput = pinForm.querySelector('input[name="login"]');
    const dots = Array.from(pinForm.querySelectorAll("[data-pin-dot]"));
    const keypad = pinForm.querySelector("[data-omnis-keypad]");

    const syncDots = () => {
      if (!passwordInput || dots.length === 0) return;
      const len = passwordInput.value.length;
      dots.forEach((dot, idx) => {
        dot.classList.toggle("is-filled", idx < len);
      });
    };

    if (passwordInput) {
      passwordInput.addEventListener("input", syncDots);
      syncDots();
    }

    if (keypad && passwordInput) {
      keypad.addEventListener("click", (event) => {
        const btn = event.target.closest("[data-key]");
        if (!btn) return;
        const key = btn.getAttribute("data-key");

        if (key === "backspace") {
          passwordInput.value = passwordInput.value.slice(0, -1);
          passwordInput.dispatchEvent(new Event("input", { bubbles: true }));
          return;
        }

        if (key === "clear") {
          passwordInput.value = "";
          passwordInput.dispatchEvent(new Event("input", { bubbles: true }));
          return;
        }

        if (/^[0-9]$/.test(key) && passwordInput.value.length < 4) {
          passwordInput.value += key;
          passwordInput.dispatchEvent(new Event("input", { bubbles: true }));
          if (loginInput && !loginInput.value.trim()) {
            loginInput.focus();
          }
        }
      });
    }
  }

  // Balance hide/show toggle
  const toggleBtn = document.querySelector("[data-toggle-balance]");
  const balanceDisplay = document.querySelector("[data-balance-value]");
  if (toggleBtn && balanceDisplay) {
    const originalText = balanceDisplay.textContent.trim();
    let hidden = false;
    toggleBtn.addEventListener("click", () => {
      hidden = !hidden;
      balanceDisplay.textContent = hidden ? "••••" : originalText;
      toggleBtn.textContent = hidden ? "Show" : "Hide";
      toggleBtn.setAttribute("aria-pressed", String(hidden));
    });
  }

  // Live transfer summary preview
  const transForm = document.querySelector("[data-omnis-transfer-form]");
  if (transForm) {
    const toSelect = transForm.querySelector('select[name="to"]');
    const amountInput = transForm.querySelector('input[name="amount"]');
    const summaryTo = transForm.querySelector("[data-summary-to]");
    const summaryAmount = transForm.querySelector("[data-summary-amount]");

    const updateSummary = () => {
      if (summaryTo && toSelect) {
        summaryTo.textContent = toSelect.value || "Not selected";
      }
      if (summaryAmount && amountInput) {
        const val = amountInput.value.trim();
        summaryAmount.textContent = val ? `${val} OMNIS` : "0 OMNIS";
      }
    };

    if (toSelect) toSelect.addEventListener("change", updateSummary);
    if (amountInput) amountInput.addEventListener("input", updateSummary);
    updateSummary();
  }

  // Loading state on form submission while preserving native POST flow
  document.addEventListener("submit", (event) => {
    const form = event.target;
    if (!(form instanceof HTMLFormElement)) return;
    const submitBtn = form.querySelector('button[type="submit"], button:not([type])');
    if (submitBtn && !submitBtn.dataset.noDisable) {
      submitBtn.classList.add("is-loading");
      submitBtn.setAttribute("aria-busy", "true");
      window.setTimeout(() => {
        submitBtn.disabled = true;
      }, 0);
    }
  });
})();