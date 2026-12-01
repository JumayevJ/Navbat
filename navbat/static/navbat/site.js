const theme = document.getElementById("theme");
const scheme = window.matchMedia("(prefers-color-scheme: dark)");

function setTheme(preference) {
  document.documentElement.dataset.theme = preference;
  theme.setAttribute("aria-pressed", String(preference === "dark"));
}
if (theme) {
  let preference;
  try { preference = localStorage.getItem("navbat-theme"); } catch {}
  setTheme(preference || (scheme.matches ? "dark" : "light"));
  theme.hidden = false;
  theme.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    setTheme(next);
    try { localStorage.setItem("navbat-theme", next); } catch {}
  });
}

const connection = document.querySelector("[data-connection]");
function watch(url, accept, update) {
  async function poll() {
    try {
      const response = await fetch(url, {
        cache: "no-store", headers: { Accept: accept }, signal: AbortSignal.timeout(7000),
      });
      if (!response.ok || response.redirected) throw new Error("Live data is unavailable.");
      const data = accept === "application/json" ? await response.json() : await response.text();
      update(data);
      if (connection) connection.hidden = true;
    } catch {
      if (connection) connection.hidden = false;
    } finally {
      window.setTimeout(poll, 2000);
    }
  }
  window.setTimeout(poll, 1000);
}

function showText(element, text) {
  if (element.textContent.trim() !== String(text)) element.textContent = text;
}

const ticket = document.querySelector("[data-ticket]");
if (ticket) {
  const copy = JSON.parse(document.getElementById("translations").textContent);
  const status = document.getElementById("ticket-status");
  const metrics = document.getElementById("ticket-metrics");
  const alerts = document.getElementById("enable-alerts");
  const alertNote = document.getElementById("alert-note");
  const canNotify = window.isSecureContext && "Notification" in window;
  let notificationWorker;
  async function notify(body) {
    const options = { body, tag: "navbat-ticket-" + location.pathname, data: { url: location.href } };
    try {
      if ("serviceWorker" in navigator) {
        notificationWorker ||= navigator.serviceWorker.register("/notifications-worker.js")
          .then(() => navigator.serviceWorker.ready);
        const worker = await notificationWorker;
        await worker.showNotification("NAVBAT", options);
        return;
      }
    } catch {
      notificationWorker = undefined;
    }
    try { new Notification("NAVBAT", options); } catch {}
  }
  let previousCall;
  let wasApproaching = false;
  let hasSnapshot = false;
  if (canNotify && Notification.permission === "default" && !["completed", "cancelled"].includes(status.dataset.state)) {
    alerts.hidden = false;
    alerts.addEventListener("click", async () => {
      try { await Notification.requestPermission(); }
      finally { alerts.hidden = Notification.permission !== "default"; }
    });
  }
  watch(ticket.dataset.ticket, "application/json", (state) => {
    const waiting = state.status === "waiting";
    const done = ["completed", "cancelled"].includes(state.status);
    const approaching = waiting && state.ahead <= 1;
    const newlyCalled = state.status === "called" &&
      (status.dataset.state !== "called" || (hasSnapshot && state.called_at !== previousCall));
    if (newlyCalled || (approaching && !wasApproaching)) {
      if (canNotify && Notification.permission === "granted") {
        void notify(newlyCalled ? copy.called : copy.approaching);
      }
    }
    wasApproaching = approaching;
    previousCall = state.called_at;
    hasSnapshot = true;
    alertNote.hidden = !approaching;
    status.dataset.state = state.status;
    showText(status, copy[state.status]);
    metrics.hidden = !waiting;
    if (waiting) {
      showText(document.getElementById("position"), state.position);
      showText(document.getElementById("ahead"), state.ahead);
      showText(document.getElementById("eta"), state.eta + " " + copy.minutes);
    }
    document.getElementById("paused").hidden = !waiting || !state.paused;
    document.getElementById("ticket-cancel").hidden = done;
    document.getElementById("ticket-return").hidden = !done;
    if (done) alerts.hidden = true;
  });
}

const display = document.querySelector("[data-display]");
if (display) {
  watch(display.dataset.display, "application/json", (state) => {
    const number = state.serving === null ? "—" : "#" + String(state.serving).padStart(3, "0");
    showText(document.getElementById("serving"), number);
    showText(document.getElementById("waiting-count"), state.waiting);
    document.getElementById("paused").hidden = !state.paused;
  });
}

const desk = document.querySelector("[data-desk]");
if (desk) {
  watch(desk.dataset.desk, "text/html", (html) => {
    const documentFragment = new DOMParser().parseFromString(html, "text/html");
    const next = documentFragment.querySelector("[data-version]");
    if (!next) throw new Error("Queue desk is unavailable.");
    if (next.dataset.version === desk.firstElementChild.dataset.version) return;
    const currentControl = document.activeElement;
    const wasInside = desk.contains(currentControl);
    const oldNumber = currentControl.form?.elements.namedItem("number")?.value;
    desk.replaceChildren(next);
    if (wasInside) {
      const sameControl = [...desk.querySelectorAll("button")].find((button) =>
        button.value === currentControl.value &&
        button.form.elements.namedItem("number")?.value === oldNumber
      );
      (sameControl || desk.querySelector("button"))?.focus();
    }
  });
}
