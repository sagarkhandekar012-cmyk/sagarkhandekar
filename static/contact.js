"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("contact-form");
  const status = document.getElementById("contact-result");
  const button = document.getElementById("contact-submit");
  if (!form || !status || !button) return;
  const health = document.getElementById("contact-health");
  const retry = document.getElementById("contact-retry");
  let ready = false;
  let attachmentsReady = false;
  let busy = false;
  let checking = false;
  async function checkHealth() {
    if (checking || busy) return;
    checking = true;
    button.disabled = true;
    ready = false;
    health.hidden = false;
    health.textContent = "Checking secure messaging service…";
    retry.hidden = true;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 10000);
    try {
      const response = await fetch(new URL("/health", form.action), {cache: "no-store", signal: controller.signal});
      const result = await response.json();
      if (!response.ok || result.status !== "ok" || result.contact_ready !== true) throw new Error("not ready");
      ready = true;
      attachmentsReady = result.attachments === true;
      health.hidden = true;
      button.disabled = false;
    } catch {
      health.textContent = "Online messaging is temporarily unavailable. Please retry or use direct email.";
      retry.hidden = false;
    } finally { checking = false; clearTimeout(timer); }
  }
  if (!health || !retry) return;
  retry.addEventListener("click", checkHealth);
  window.addEventListener("focus", () => { if (!ready) checkHealth(); });
  checkHealth();
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (!ready || !form.reportValidity() || button.disabled) return;
    const data = new FormData(form);
    const token = data.get("cf-turnstile-response");
    if (!token) { status.textContent = "Please complete the security check."; return; }
    const body = {name: data.get("name"), company: data.get("company"), phone: data.get("phone"), email: data.get("email"), subject: data.get("subject"), message: data.get("message"), website: data.get("website"), token};
    const file = data.get("attachment");
    if (file && file.name) {
      if (!/\.(pdf|docx?)$/i.test(file.name) || !file.size || file.size > 5*1024*1024) {
        status.textContent = "Please choose one PDF, DOC or DOCX file up to 5 MB."; return;
      }
      if (!attachmentsReady) { status.textContent = "Attachment delivery is not yet available. Please retry after the service is updated, or use direct email."; return; }
    }
    busy = true; button.disabled = true; status.textContent = "Sending your message…";
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 90000);
    try {
      if (file && file.name) {
        const content = await new Promise((resolve, reject) => {
          const reader = new FileReader();
          reader.onload = () => resolve(String(reader.result).split(",")[1]);
          reader.onerror = reject;
          reader.readAsDataURL(file);
        });
        body.attachment = {name: file.name, content};
      }
      const response = await fetch(form.action, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body), signal: controller.signal});
      const result = await response.json();
      if (!response.ok || result.success !== true) { status.textContent = result.error || "Message could not be sent. Please use direct email."; }
      else if (body.attachment && result.attachment_accepted !== true) { status.textContent = "Message delivery was accepted, but attachment delivery could not be confirmed. Please use direct email for the document."; }
      else { form.reset(); status.textContent = "Thank you! Your message has been accepted for delivery."; }
    } catch (error) { status.textContent = "Unable to confirm delivery. Please use direct email or try again later."; }
    finally { clearTimeout(timeout); busy = false; button.disabled = !ready; if (window.turnstile) window.turnstile.reset(); }
  });
});
