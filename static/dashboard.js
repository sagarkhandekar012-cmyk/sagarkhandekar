"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const get = id => document.getElementById(id);
  const header = document.querySelector("header");
  if (header) {
    const updateNavHeight = () => document.documentElement.style.setProperty("--nav-height", Math.ceil(header.getBoundingClientRect().height) + "px");
    updateNavHeight();
    if (typeof ResizeObserver !== "undefined") new ResizeObserver(updateNavHeight).observe(header);
    window.addEventListener("resize", updateNavHeight);
  }
  const navLinks = Array.from(document.querySelectorAll("nav .navlinks a[href^='#']"));
  const navTargets = navLinks.map(link=>({link,section:get(link.hash.slice(1))})).filter(item=>item.section);
  const activeSection=()=>{
    const offset=(header?.getBoundingClientRect().bottom||0)+110;
    const current=navTargets.filter(item=>item.section.getBoundingClientRect().top<=offset).sort((a,b)=>b.section.getBoundingClientRect().top-a.section.getBoundingClientRect().top)[0];
    for(const {link} of navTargets){if(current?.link===link)link.setAttribute("aria-current","location");else link.removeAttribute("aria-current");}
  };
  let queued=false;
  function scheduleActive(){if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;activeSection();});}}
  window.addEventListener("scroll",scheduleActive,{passive:true});window.addEventListener("resize",scheduleActive);activeSection();
  const marquee=document.querySelector(".tech-marquee"),motion=marquee?.querySelector(".marquee-toggle");
  if(marquee){
    const viewport=marquee.querySelector(".marquee-window"),track=marquee.querySelector(".marquee-track"),group=marquee.querySelector(".marquee-group");
    const sizeBrands=()=>{const w=viewport.clientWidth;if(!w)return;group.style.setProperty("--brand-row-width",(w+100)+"px");track.style.setProperty("--brand-travel",Math.max(0,group.scrollWidth-w)+"px");};
    sizeBrands();if("ResizeObserver" in window)new ResizeObserver(sizeBrands).observe(viewport);else window.addEventListener("resize",sizeBrands);
    document.fonts?.ready.then(sizeBrands);
  }
  if(motion)motion.addEventListener("click",()=>{const paused=marquee.classList.toggle("is-paused");motion.setAttribute("aria-pressed",String(paused));motion.textContent=paused?"Resume motion":"Pause motion";});
  const toggle = get("theme-toggle");
  if (toggle) {
    function setTheme(mode) {
      document.documentElement.dataset.colorMode = mode;
      toggle.setAttribute("aria-pressed", String(mode === "dark"));
      toggle.setAttribute("aria-label", mode === "dark" ? "Switch to light mode" : "Switch to dark mode");
      toggle.textContent = mode === "dark" ? "☀ Light mode" : "◐ Dark mode";
    }
    let saved = "light";
    try { saved = localStorage.getItem("portfolio-theme") === "dark" ? "dark" : "light"; } catch (_) {}
    setTheme(saved);
    toggle.addEventListener("click", () => {
      const mode = document.documentElement.dataset.colorMode === "dark" ? "light" : "dark";
      setTheme(mode);
      try { localStorage.setItem("portfolio-theme", mode); } catch (_) {}
    });
  }
  const checks = {
    navigation: () => Array.from(document.querySelectorAll('nav a[href^="#"]')).every(a => get(a.getAttribute("href").slice(1))),
    sections: () => ["about","experience","skills","work","automation","credentials","contact"].every(id => get(id)),
    email: () => { const input = document.createElement("input"); input.type = "email"; input.required = true; input.value = "invalid"; const rejected = !input.checkValidity(); input.value = "tester@example.com"; return rejected && input.checkValidity(); },
    required: () => { const form = document.querySelector("#contact form"); return ["name","email","country_code","phone","subject","message"].every(name => form && form.elements.namedItem(name) && form.elements.namedItem(name).required); },
    viewport: () => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2
  };
  get("run-checks").addEventListener("click", () => {
    const start = performance.now(); let passed = 0;
    Object.entries(checks).forEach(([name, check]) => {
      let ok = false; try { ok = Boolean(check()); } catch (error) { ok = false; }
      const row = document.querySelector('[data-check="' + name + '"]');
      row.classList.toggle("pass", ok); row.classList.toggle("fail", !ok);
      row.querySelector("span").textContent = ok ? "✓ PASS" : "× FAIL";
      if (ok) passed++;
    });
    get("lab-score").textContent = passed + "/5";
    get("lab-status").textContent = passed + " PASSED · " + (5-passed) + " FAILED";
    get("lab-total").textContent = passed + " passed / " + (5-passed) + " failed";
    get("lab-ring").classList.toggle("pass", passed === 5);
    get("lab-ring").classList.toggle("fail", passed !== 5);
    get("lab-log").textContent = "› Completed in " + (performance.now()-start).toFixed(1) + " ms. No messages sent.";
  });
  const search = get("repo-search");
  if (search) {
    const cards = Array.from(document.querySelectorAll(".repo-card"));
    const filterRepositories = () => {
      let count = 0; const query = search.value.trim().toLowerCase();
      cards.forEach(card => { const match = card.textContent.toLowerCase().includes(query); card.hidden = !match; if (match) count++; });
      get("repo-count").textContent = count + " of " + cards.length + " repositories";
    };
    search.addEventListener("input", filterRepositories);
    filterRepositories();
  }
});
