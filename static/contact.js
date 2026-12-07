"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("contact-form");
  const status = document.getElementById("contact-result");
  const button = document.getElementById("contact-submit");
  if (!form || !status || !button) return;
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (!form.reportValidity() || button.disabled) return;
    const data = new FormData(form);
    const token = data.get("cf-turnstile-response");
    if (!token) { status.textContent = "Please complete the security check."; return; }
    const body = {name: data.get("name"), email: data.get("email"), subject: data.get("subject"), message: data.get("message"), website: data.get("website"), token};
    button.disabled = true; status.textContent = "Sending your message…";
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 90000);
    try {
      const response = await fetch(form.action, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body), signal: controller.signal});
      const result = await response.json();
      if (!response.ok || result.success !== true) { status.textContent = result.error || "Message could not be sent. Please use direct email."; }
      else { form.reset(); status.textContent = "Thank you! Your message has been accepted for delivery."; }
    } catch (error) { status.textContent = "Unable to confirm delivery. Please use direct email or try again later."; }
    finally { clearTimeout(timeout); button.disabled = false; if (window.turnstile) window.turnstile.reset(); }
  });
});
