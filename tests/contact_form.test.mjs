import {test} from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import vm from "node:vm";
const code=await readFile(new URL("../static/contact.js",import.meta.url),"utf8");

function setup({attachment=false, response={success:true,attachment_accepted:true}, fail=false, token="verified",countryCode="+91",nationalPhone="9876543210"}={}) {
  const calls=[]; let reset=0, resetCaptcha=0, submit;
  const status={textContent:""};
  const button={disabled:true,textContent:"Send message ↗"};
  const file=attachment?{name:"JD.pdf",size:10}:null;
  const fields={name:"Recruiter",email:"recruiter@example.com",company:"Example",country_code:countryCode,phone:nationalPhone,subject:"QA role",message:"Please review the job description.",website:"","cf-turnstile-response":token,attachment:file};
  const form={action:"https://example.com/api/contact",reportValidity:()=>true,reset:()=>{reset++},addEventListener:(name,fn)=>{if(name==="submit")submit=fn;}};
  const document={getElementById:id=>({"contact-form":form,"contact-result":status,"contact-submit":button}[id]||null),addEventListener:(event,fn)=>fn()};
  class Reader {readAsDataURL(){this.result="data:application/pdf;base64,JVBERi0xLjQ=";this.onload();}}
  const sandbox={document,window:{turnstile:{reset:()=>{resetCaptcha++}}},FormData:class{get(k){return fields[k]}},FileReader:Reader,AbortController,setTimeout,clearTimeout,fetch:async(url,opts)=>{calls.push({url,opts});if(fail)throw Error("network");return {ok:true,json:async()=>response}}};
  vm.runInNewContext(code,sandbox);
  return {calls,status,button,send:()=>submit({preventDefault(){}}),resets:()=>[reset,resetCaptcha]};
}
test("first click submits immediately without health or retry",async()=>{const x=setup();assert.equal(x.button.disabled,false);assert.equal(x.calls.length,0);await x.send();assert.equal(x.calls.length,1);assert.equal(x.calls[0].opts.method,"POST");assert.equal(JSON.parse(x.calls[0].opts.body).phone,"+919876543210");assert.deepEqual(x.resets(),[1,1]);assert.equal(x.button.disabled,false);assert.match(x.status.textContent,/accepted for delivery/);});
test("attachment submits on first click",async()=>{const x=setup({attachment:true});await x.send();assert.equal(x.calls.length,1);assert.equal(JSON.parse(x.calls[0].opts.body).attachment.name,"JD.pdf");assert.match(x.status.textContent,/message and attachment/);});
test("missing captcha does not submit",async()=>{const x=setup({token:""});await x.send();assert.equal(x.calls.length,0);assert.match(x.status.textContent,/security check/);});
test("network failure keeps input and permits another attempt",async()=>{const x=setup({fail:true});await x.send();assert.equal(x.calls.length,1);assert.deepEqual(x.resets(),[0,1]);assert.equal(x.button.disabled,false);assert.match(x.status.textContent,/Unable to confirm/);});
test("unconfirmed attachment is not reported as success",async()=>{const x=setup({attachment:true,response:{success:true}});await x.send();assert.deepEqual(x.resets(),[0,1]);assert.match(x.status.textContent,/attachment delivery could not be confirmed/);});

test("international country code selection is sent with national number",async()=>{const x=setup({countryCode:"+44",nationalPhone:"7700 900123"});await x.send();assert.equal(JSON.parse(x.calls[0].opts.body).phone,"+447700900123");});
