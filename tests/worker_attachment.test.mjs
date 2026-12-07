import {test} from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
const code=await readFile(new URL("../cloudflare/worker.js",import.meta.url),"utf8");
const {default:worker}=await import("data:text/javascript;base64,"+Buffer.from(code).toString("base64"));
const origin="https://sagarkhandekar012-cmyk.github.io";
const env={BREVO_API_KEY:"mock",TURNSTILE_SECRET:"mock",BREVO_SENDER_EMAIL:"sender@example.com",BREVO_RECIPIENT_EMAIL:"owner@example.com"};
const body={name:"Recruiter",email:"recruiter@example.com",subject:"QA role",message:"Please review the attached JD.",phone:"+91 9876543210",company:"Example",token:"mock"};
const submit=extra=>worker.fetch(new Request("https://example.com/api/contact",{method:"POST",headers:{Origin:origin,"Content-Type":"application/json"},body:JSON.stringify({...body,...extra})}),env);
test("health advertises attachment support",async()=>{const r=await worker.fetch(new Request("https://example.com/health"),env);assert.equal((await r.json()).attachments,true)});
test("Brevo receives attachment; invalid file rejected; optional works",async()=>{
 const saved=globalThis.fetch;let calls=[];
 globalThis.fetch=async(url,opts)=>{calls.push({url,opts});return url.includes("turnstile")?Response.json({success:true,hostname:"sagarkhandekar012-cmyk.github.io",action:"portfolio_contact"}):new Response("{}",{status:201});};
 try {
  const attachment={name:"job-description.pdf",content:Buffer.from("%PDF-1.4\nexample").toString("base64")};
  const ok=await submit({attachment});assert.equal(ok.status,200);assert.equal((await ok.json()).attachment_accepted,true);assert.deepEqual(JSON.parse(calls[1].opts.body).attachment,[attachment]);
  calls=[];assert.equal((await submit({attachment:{name:"fake.pdf",content:"aGVsbG8="}})).status,400);assert.equal(calls.length,0);
  const noFile=await submit({});assert.equal(noFile.status,200);assert.equal((await noFile.json()).attachment_accepted,false);assert.equal(JSON.parse(calls[1].opts.body).attachment,undefined);
 } finally {globalThis.fetch=saved;}
});
