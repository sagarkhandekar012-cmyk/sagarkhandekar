import { chromium } from "playwright";
import assert from "node:assert/strict";
import {mkdir} from "node:fs/promises";
const base=process.env.DEMO_URL || "http://127.0.0.1:8000";
await mkdir("dist/media",{recursive:true});
const browser=await chromium.launch({headless:true});
let context;
try {
  context=await browser.newContext({viewport:{width:1280,height:720},recordVideo:{dir:"/tmp/portfolio-demo-videos",size:{width:1280,height:720}}});
  await context.route("**/*",route=>{const url=new URL(route.request().url());return url.origin===new URL(base).origin?route.continue():route.abort()});
  const page=await context.newPage();
  await page.goto(base,{waitUntil:"domcontentloaded"});
  await page.getByRole("heading",{name:/Software\s*Tester/}).waitFor();
  await page.getByRole("link",{name:"QA Lab",exact:true}).click();
  await page.getByRole("button",{name:"Run checks"}).scrollIntoViewIfNeeded();
  await page.waitForTimeout(1100);
  await page.getByRole("button",{name:"Run checks"}).click();
  assert.equal(await page.locator("#lab-score").textContent(),"5/5");
  assert.match(await page.locator("#lab-status").textContent(),/5 PASSED/);
  await page.waitForTimeout(2000);
  const video=page.video();
  await context.close();context=null;
  await video.saveAs("dist/media/playwright-demo.webm");
  // Additional browser checks do not submit the contact form.
  const mobile=await browser.newContext({viewport:{width:390,height:844}});
  await mobile.route("**/*",route=>new URL(route.request().url()).origin===new URL(base).origin?route.continue():route.abort());
  const phone=await mobile.newPage();
  await phone.goto(base,{waitUntil:"domcontentloaded"});
  await phone.getByRole("button",{name:"Switch to dark mode"}).click();
  assert.equal(await phone.locator("html").getAttribute("data-color-mode"),"dark");
  assert.equal(await phone.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+2),true);
  await phone.reload({waitUntil:"domcontentloaded"});
  assert.equal(await phone.locator("html").getAttribute("data-color-mode"),"dark");
  await phone.getByRole("button",{name:"Switch to light mode"}).click();
  assert.equal(await phone.locator("html").getAttribute("data-color-mode"),"light");
  await mobile.close();
  console.log("Recorded real Chromium QA Lab run (5/5), mobile viewport and theme toggle checks passed.");
} finally {if(context)await context.close();await browser.close();}
