"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("contact-form");
  if (!form) return;
  const names = ["name","company","email","country_code","phone","subject","message","attachment"];
  const get = name => form.elements.namedItem(name);
  const value = name => get(name).value.trim();
  const required = {name:"Please enter your full name.",email:"Please enter your email address.",country_code:"Please select your country code.",phone:"Please enter your phone number.",subject:"Please enter a subject.",message:"Please enter your message."};
  const max = {name:100,company:120,email:254,subject:150,message:3000};
  const lengths = {"+91":[10],"+1":[10],"+44":[10],"+971":[9],"+968":[8],"+966":[9],"+974":[8],"+965":[8],"+973":[8],"+65":[8],"+61":[9],"+33":[9],"+31":[9],"+92":[10],"+880":[10],"+94":[9]};
  function error(name) {
    const f = get(name), v = value(name);
    if (!v && required[name]) return required[name];
    if (max[name] && v.length > max[name]) return "Maximum " + max[name] + " characters allowed.";
    if (["name","company","subject"].includes(name) && /[\r\n]/.test(v)) return "Please enter a single line of text.";
    if (name === "email" && v && (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) || f.validity.typeMismatch)) return "Please enter a valid email address (name@company.com).";
    if (name === "country_code" && v && !Array.from(f.options).some(option => option.value === v)) return "Select a valid country code.";
    if (name === "phone" && v) {
      const code = value("country_code"), digits = v.replace(/\D/g,"");
      if (!/^[0-9 ().-]+$/.test(v) || !/\d/.test(digits) || digits.length < 6 || (code+digits).replace(/\D/g,"").length > 15) return "Enter a valid national number without the country code.";
      if (code === "+91" && lengths[code] && !lengths[code].includes(digits.length)) return "Enter a " + lengths[code].join(" or ") + "-digit number for " + code + ".";
      if (code === "+91" && !/^[6-9]\d{9}$/.test(digits)) return "Enter a valid 10-digit Indian mobile number.";
    }
    if (name === "message" && v && v.length < 10) return "Please enter at least 10 characters.";
    if (name === "attachment" && f.files.length) {
      const file = f.files[0];
      if (!/\.(pdf|docx?)$/i.test(file.name)) return "Choose a PDF, DOC or DOCX file.";
      if (!file.size || file.size > 5*1024*1024) return "Choose a non-empty file up to 5 MB.";
    }
    return "";
  }
  function validate(name) {
    const f = get(name), message = error(name), node = document.getElementById("error-"+name);
    f.setCustomValidity(message); f.setAttribute("aria-invalid", String(Boolean(message)));
    node.textContent = message; node.hidden = !message; return !message;
  }
  const touched = new Set();
  for (const name of names) {
    const f = get(name);
    f.addEventListener("blur", () => {touched.add(name);validate(name);});
    f.addEventListener("input", () => {
      if (touched.has(name)) validate(name);
      if (name === "country_code") {
        const placeholder = value(name)==="+91" ? "98765 43210" : "Enter phone number";
        get("phone").placeholder = placeholder;
        if (touched.has("phone")) validate("phone");
      }
    });
    if(name==="country_code") f.addEventListener("change",()=>{touched.add(name);validate(name);get("phone").placeholder=value(name)==="+91"?"98765 43210":"Enter phone number";if(touched.has("phone"))validate("phone");});
    if(name==="attachment") f.addEventListener("change",()=>{touched.add(name);validate(name);});
  }
  form.noValidate = true;
  form.addEventListener("submit", event => {
    const invalid = names.filter(name=>{touched.add(name);return !validate(name);});
    if(invalid.length){event.preventDefault();event.stopImmediatePropagation();get(invalid[0]).focus();}
  }, true);
  form.addEventListener("reset", () => {
    touched.clear();
    for(const name of names){const f=get(name), node=document.getElementById("error-"+name);f.setCustomValidity("");f.removeAttribute("aria-invalid");node.textContent="";node.hidden=true;}
    get("phone").placeholder="98765 43210";
  });
});
