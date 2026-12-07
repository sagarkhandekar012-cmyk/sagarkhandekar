const ORIGIN = "https://sagarkhandekar012-cmyk.github.io";
const HOSTNAME = "sagarkhandekar012-cmyk.github.io";
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function respond(request, body, status = 200) {
  const headers = new Headers({"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","Vary":"Origin","X-Content-Type-Options":"nosniff"});
  if (request.headers.get("Origin") === ORIGIN) {
    headers.set("Access-Control-Allow-Origin", ORIGIN);
    headers.set("Access-Control-Allow-Methods", "POST, OPTIONS");
    headers.set("Access-Control-Allow-Headers", "Content-Type");
  }
  return new Response(status === 204 ? null : JSON.stringify(body), {status, headers});
}
const MAX_FILE = 5 * 1024 * 1024;
const MAX_BODY = 4 * Math.ceil(MAX_FILE / 3) + 32768;
function attachment(value) {
  if (value == null) return null;
  if (typeof value !== "object" || typeof value.name !== "string" || typeof value.content !== "string") throw Error("invalid attachment");
  const ext = /\.(pdf|docx?)$/i.exec(value.name)?.[1]?.toLowerCase();
  const encoded = value.content;
  if (!ext || value.name.length > 180 || /[\\/\x00-\x1f\x7f]/.test(value.name) || !encoded || encoded.length > 4*Math.ceil(MAX_FILE/3) || encoded.length % 4 || /[^A-Za-z0-9+/=]/.test(encoded)) throw Error("invalid attachment");
  const bytes = atob(encoded);
  if (!bytes.length || bytes.length > MAX_FILE) throw Error("invalid attachment");
  const prefix = Array.from(bytes.slice(0,8), c => c.charCodeAt(0));
  const matches = ext === "pdf" ? bytes.startsWith("%PDF-") : ext === "docx" ? prefix.slice(0,4).join(",") === "80,75,3,4" : prefix.join(",") === "208,207,17,224,161,177,26,225";
  if (!matches) throw Error("invalid attachment");
  return {name:value.name.replace(/[^\p{L}\p{N} ._()-]/gu,"_"),content:encoded};
}
function fields(data) {
  if (!data || typeof data !== "object" || data.website) return null;
  const vals = ["name","email","subject","message"].map(k => typeof data[k] === "string" ? data[k].trim() : "");
  const [name,email,subject,message] = vals;
  if (!name || name.length > 100 || email.length > 254 || !EMAIL.test(email) || !subject || subject.length > 150 || message.length < 10 || message.length > 3000 || /[\r\n]/.test(name+email+subject)) return null;
  const company = typeof data.company === "string" ? data.company.trim() : "";
  const phone = typeof data.phone === "string" ? data.phone.trim() : "";
  if (company.length > 120 || /[\r\n]/.test(company) || !/^[+0-9 ().-]{7,30}$/.test(phone) || phone.replace(/\D/g,"").length < 7 || phone.replace(/\D/g,"").length > 15) return null;
  return {name,email,subject,message,company,phone};
}
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const reply = (data, status) => respond(request, data, status);
    if (url.pathname === "/health" && request.method === "GET") return reply({status:"ok", contact_ready:Boolean(env.BREVO_API_KEY && env.TURNSTILE_SECRET && env.BREVO_SENDER_EMAIL && env.BREVO_RECIPIENT_EMAIL), attachments:true},200);
    if (url.pathname !== "/api/contact") return reply({error:"Not found."},404);
    if (request.headers.get("Origin") !== ORIGIN) return reply({error:"Origin not allowed."},403);
    if (request.method === "OPTIONS") return reply(null,204);
    if (request.method !== "POST") return reply({error:"Method not allowed."},405);
    if (!(request.headers.get("Content-Type") || "").toLowerCase().startsWith("application/json")) return reply({error:"Expected JSON."},415);
    if (!env.BREVO_API_KEY || !env.TURNSTILE_SECRET || !env.BREVO_SENDER_EMAIL || !env.BREVO_RECIPIENT_EMAIL) return reply({error:"Online messaging is unavailable. Please use direct email."},503);
    let data;
    try {
      const reader = request.body?.getReader();
      if (!reader) return reply({error:"Missing body."},400);
      let size = 0; const chunks = [];
      while (true) {
        const {done,value} = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > MAX_BODY) { await reader.cancel(); return reply({error:"Request too large."},413); }
        chunks.push(value);
      }
      const bytes = new Uint8Array(size); let offset=0;
      for (const chunk of chunks) { bytes.set(chunk,offset); offset+=chunk.byteLength; }
      data=JSON.parse(new TextDecoder().decode(bytes));
    } catch { return reply({error:"Invalid request."},400); }
    const contact=fields(data);
    if (!contact) return reply({error:"Please check your details and message length."},400);
    if (typeof data.token !== "string" || !data.token || data.token.length > 2048) return reply({error:"Please complete the security check."},400);
    let file;
    try { file = attachment(data.attachment); } catch { return reply({error:"Invalid attachment. Use one PDF, DOC or DOCX file up to 5 MB."},400); }
    try {
      const verify = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
        method:"POST", body:new URLSearchParams({secret:env.TURNSTILE_SECRET,response:data.token})
      });
      const result = await verify.json();
      if (!verify.ok || result.success !== true || result.hostname !== HOSTNAME || result.action !== "portfolio_contact") return reply({error:"Security check failed. Please try again."},400);
      const send = await fetch("https://api.brevo.com/v3/smtp/email",{
        method:"POST",headers:{"api-key":env.BREVO_API_KEY,"Content-Type":"application/json","Accept":"application/json"},
        body:JSON.stringify({sender:{name:"Portfolio contact",email:env.BREVO_SENDER_EMAIL},to:[{email:env.BREVO_RECIPIENT_EMAIL}],replyTo:{name:contact.name,email:contact.email},subject:"Portfolio: "+contact.subject,...(file ? {attachment:[file]} : {}),textContent:"Name: "+contact.name+"\nEmail: "+contact.email+"\nCompany: "+(contact.company || "Not provided")+"\nPhone: "+contact.phone+"\n\n"+contact.message})
      });
      if (send.status === 201) return reply({success:true,attachment_accepted:Boolean(file)},200);
    } catch { /* do not log secrets or personal messages */ }
    return reply({error:"Message could not be sent. Please retry or use direct email."},502);
  }
};
