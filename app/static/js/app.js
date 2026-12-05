/* AgroCare AI — progressive enhancement only. */
(function () {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const csrf = $('meta[name="csrf-token"]')?.content || "";

  /* Mobile navigation */
  const menuButton = $("[data-menu-toggle]");
  const nav = $("#site-nav");
  if (menuButton && nav) {
    menuButton.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      menuButton.setAttribute("aria-expanded", String(open));
    });
  }

  /* Flash messages */
  $$("[data-dismiss-flash]").forEach((button) => {
    button.addEventListener("click", () => button.closest(".flash")?.remove());
  });

  /* Destructive actions */
  $$("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  /* Upload preview and drag/drop */
  $$("[data-dropzone]").forEach((zone) => {
    const input = $("[data-file-input]", zone);
    const empty = $("[data-dropzone-empty]", zone);
    const preview = $("[data-dropzone-preview]", zone);
    const image = $("[data-preview-image]", zone);
    const name = $("[data-preview-name]", zone);
    const remove = $("[data-remove-file]", zone);
    if (!input || !empty || !preview) return;
    let objectUrl = null;

    const showFile = (file) => {
      if (!file) return;
      if (!/^image\/(jpeg|png|webp)$/.test(file.type)) {
        window.alert("Please choose a JPG, PNG or WebP image.");
        input.value = "";
        return;
      }
      if (file.size > 8 * 1024 * 1024) {
        window.alert("That photo is larger than 8 MB. Please choose a smaller image.");
        input.value = "";
        return;
      }
      if (objectUrl) URL.revokeObjectURL(objectUrl);
      objectUrl = URL.createObjectURL(file);
      image.src = objectUrl;
      image.alt = `Preview of ${file.name}`;
      name.textContent = `${file.name} · ${(file.size / 1024 / 1024).toFixed(1)} MB`;
      empty.hidden = true;
      preview.hidden = false;
    };

    const clearFile = () => {
      input.value = "";
      if (objectUrl) URL.revokeObjectURL(objectUrl);
      objectUrl = null;
      image.removeAttribute("src");
      preview.hidden = true;
      empty.hidden = false;
    };

    input.addEventListener("change", () => showFile(input.files[0]));
    remove?.addEventListener("click", (event) => {
      event.preventDefault();
      event.stopPropagation();
      clearFile();
    });

    ["dragenter", "dragover"].forEach((eventName) => {
      zone.addEventListener(eventName, (event) => {
        event.preventDefault();
        zone.classList.add("is-dragging");
      });
    });
    ["dragleave", "drop"].forEach((eventName) => {
      zone.addEventListener(eventName, (event) => {
        event.preventDefault();
        zone.classList.remove("is-dragging");
      });
    });
    zone.addEventListener("drop", (event) => {
      const file = event.dataTransfer?.files?.[0];
      if (!file) return;
      const transfer = new DataTransfer();
      transfer.items.add(file);
      input.files = transfer.files;
      showFile(file);
    });
  });

  /* Screening overlay */
  const overlay = $("[data-scan-overlay]");
  $$("[data-screening-form]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!form.checkValidity()) return;
      if (overlay) overlay.hidden = false;
    });
  });

  /* Accessible tabs */
  $$("[data-tabs]").forEach((tabs) => {
    const scope = tabs.parentElement || document;
    const buttons = $$("[data-tab-target]", tabs);
    const panels = $$("[data-tab-panel]", scope);
    const activate = (target, focus = false) => {
      buttons.forEach((button) => {
        const active = button.dataset.tabTarget === target;
        button.classList.toggle("active", active);
        button.setAttribute("aria-selected", String(active));
        button.tabIndex = active ? 0 : -1;
        if (active && focus) button.focus();
      });
      panels.forEach((panel) => {
        panel.hidden = panel.dataset.tabPanel !== target;
      });
    };
    buttons.forEach((button, index) => {
      button.addEventListener("click", () => activate(button.dataset.tabTarget));
      button.addEventListener("keydown", (event) => {
        if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
        event.preventDefault();
        const offset = event.key === "ArrowRight" ? 1 : -1;
        const next = buttons[(index + offset + buttons.length) % buttons.length];
        activate(next.dataset.tabTarget, true);
      });
    });
    const initial = buttons.find((button) => button.classList.contains("active")) || buttons[0];
    if (initial) activate(initial.dataset.tabTarget);
  });

  /* Feedback */
  $$("[data-feedback]").forEach((box) => {
    const scanId = box.dataset.scanId;
    const note = $("[data-feedback-note]", box);
    const thanks = $("[data-feedback-thanks]", box);
    const buttons = $$("[data-feedback-value]", box);
    const send = $("[data-feedback-send]", box);
    let value = "";

    const submit = async () => {
      if (!value) {
        note?.focus();
        return;
      }
      try {
        const response = await fetch(`/feedback/${scanId}`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrf,
          },
          body: JSON.stringify({ helpful: value, note: note?.value || "" }),
        });
        if (!response.ok) throw new Error("request failed");
        if (thanks) {
          thanks.textContent = "Thank you — feedback recorded.";
          thanks.hidden = false;
        }
        buttons.concat(send ? [send] : []).forEach((button) => {
          button.disabled = true;
        });
      } catch (_error) {
        if (thanks) {
          thanks.textContent = "Could not send feedback. Please try again.";
          thanks.hidden = false;
        }
      }
    };

    buttons.forEach((button) => {
      button.addEventListener("click", () => {
        value = button.dataset.feedbackValue;
        buttons.forEach((other) => other.setAttribute("aria-pressed", String(other === button)));
        submit();
      });
    });
    send?.addEventListener("click", submit);
  });
})();
