"use strict";
document.addEventListener("DOMContentLoaded",()=>{
  const root=document.documentElement,canvas=document.getElementById("site-pointer-canvas");
  if(!canvas)return;
  const ctx=canvas.getContext("2d"),fine=window.matchMedia("(hover: hover) and (pointer: fine)"),reduce=window.matchMedia("(prefers-reduced-motion: reduce)");
  if(!ctx)return;
  const headingSelector="main>section:not(.hero) h2, main>section:not(.hero) h3, main>section:not(.hero) h4";
  const headings=new Map();
  // Preserve text, wrapping, heading semantics and all existing interactive controls.
  function prepare(el){
    if(headings.has(el))return headings.get(el);
    const original=el.textContent.trim(),letters=[];
    for(const node of [...el.childNodes]){
      if(node.nodeType!==Node.TEXT_NODE)continue;
      const frag=document.createDocumentFragment();
      for(const word of node.textContent.split(/(\s+)/u)){
        if(!word)continue;
        if(/^\s+$/u.test(word)||word.length>20){frag.append(document.createTextNode(word));continue;}
        const wrapper=document.createElement("span");wrapper.className="pointer-word";
        for(const char of word){const letter=document.createElement("span");letter.className="pointer-letter";letter.textContent=char;wrapper.append(letter);letters.push({el:letter,x:0,y:0,r:0});}
        frag.append(wrapper);
      }
      node.replaceWith(frag);
    }
    if(original&&!el.hasAttribute("aria-label"))el.setAttribute("aria-label",original);
    headings.set(el,letters);return letters;
  }
  // Prepare headings only on pointer interaction; untouched mobile and static views retain their original typography.
  let w=0,h=0,raf=0,last=0,x=0,y=0,oldX=0,oldY=0,active=false,glow=0,particles=[],current=null,working=new Set();
  const allowed=()=>fine.matches&&!reduce.matches&&!root.classList.contains("motion-paused")&&!document.hidden;
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  function resize(){w=window.innerWidth;h=window.innerHeight;const dpr=Math.min(window.devicePixelRatio||1,1.25);canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);}
  function clearGlyph(g){g.x=g.y=g.r=0;g.el.classList.remove("site-pointer-hot");for(const key of ["--site-letter-x","--site-letter-y","--site-letter-r","--site-letter-glow"])g.el.style.removeProperty(key);}
  function reset(){active=false;glow=0;current=null;cancelAnimationFrame(raf);raf=0;particles=[];working.forEach(clearGlyph);working.clear();ctx.clearRect(0,0,w,h);root.classList.remove("site-pointer-active");}
  function start(){if(!raf&&allowed()){last=0;raf=requestAnimationFrame(tick);}}
  function tick(now){
    raf=0;if(!allowed()){reset();return;}
    const dt=last?Math.min((now-last)/16.67,2):1;last=now;
    glow+=((active?1:0)-glow)*.15;
    const dark=root.dataset.colorMode==="dark",rgb=dark?"109,229,206":"0,128,105";
    ctx.clearRect(0,0,w,h);
    if(glow>.01){const light=ctx.createRadialGradient(x,y,0,x,y,150);light.addColorStop(0,"rgba("+rgb+","+(glow*.115)+")");light.addColorStop(.35,"rgba("+rgb+","+(glow*.065)+")");light.addColorStop(1,"rgba("+rgb+",0)");ctx.fillStyle=light;ctx.fillRect(Math.max(0,x-150),Math.max(0,y-150),300,300);}
    // Read all positions before writing transforms to minimize forced layouts.
    const updates=[];let settling=false;
    for(const g of working){const b=g.el.getBoundingClientRect(),dx=x-(b.left+b.width/2-g.x),dy=y-(b.top+b.height/2-g.y),dist=Math.hypot(dx,dy),power=active&&current?.contains(g.el)?Math.max(0,1-dist/105):0;updates.push({g,power,tx:clamp(dx*.13*power,-7,7),ty:clamp(dy*.13*power,-6,6),tr:clamp(dx*.10*power,-5,5)});}
    for(const {g,power,tx,ty,tr} of updates){
      const moving=Math.abs(tx-g.x)+Math.abs(ty-g.y)+Math.abs(tr-g.r)>.08;
      g.x=moving?g.x+(tx-g.x)*.20:tx;g.y=moving?g.y+(ty-g.y)*.20:ty;g.r=moving?g.r+(tr-g.r)*.20:tr;
      if(moving)settling=true;
      if(!power&&Math.abs(g.x)+Math.abs(g.y)+Math.abs(g.r)<.08){clearGlyph(g);working.delete(g);continue;}
      g.el.style.setProperty("--site-letter-x",g.x.toFixed(2)+"px");g.el.style.setProperty("--site-letter-y",g.y.toFixed(2)+"px");g.el.style.setProperty("--site-letter-r",g.r.toFixed(2)+"deg");g.el.style.setProperty("--site-letter-glow",(power*6).toFixed(1)+"px");g.el.classList.toggle("site-pointer-hot",power>.48);
    }
    for(const p of particles){p.life-=dt*.028;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=.018*dt;if(p.life<=0)continue;ctx.globalAlpha=p.life*.62;ctx.strokeStyle="rgb("+rgb+")";ctx.fillStyle=ctx.strokeStyle;ctx.lineWidth=1.15;
      if(p.kind===0){ctx.beginPath();ctx.moveTo(p.x-3,p.y);ctx.lineTo(p.x,p.y+3);ctx.lineTo(p.x+6,p.y-4);ctx.stroke();}
      else if(p.kind===1){ctx.strokeRect(p.x-2,p.y-2,4,4);}else{ctx.beginPath();ctx.arc(p.x,p.y,1.5,0,Math.PI*2);ctx.fill();}
    }
    ctx.globalAlpha=1;particles=particles.filter(p=>p.life>0);
    if(settling||Math.abs((active?1:0)-glow)>.01||particles.length)raf=requestAnimationFrame(tick);else if(!active)reset();
  }
  function leave(){active=false;current=null;root.classList.remove("site-pointer-active");start();}
  const onPointer=e=>{
    if(e.pointerType!=="mouse"||!allowed())return;
    const target=e.target instanceof Element?e.target:null;
    if(target?.closest("#hero-interactive")){if(active)leave();return;}
    x=e.clientX;y=e.clientY;
    if(!active||Math.hypot(x-oldX,y-oldY)>8){
      for(let i=0;i<3;i++){const a=Math.random()*Math.PI*2;particles.push({x,y,vx:Math.cos(a)*(.6+Math.random()),vy:Math.sin(a)*(.6+Math.random()),life:1,kind:i});}
      if(particles.length>42)particles.splice(0,particles.length-42);oldX=x;oldY=y;
    }
    const candidate=target?.closest(headingSelector)||null;
    current=candidate&&!candidate.closest("a,button,label,input,textarea,select")?candidate:null;
    if(current)prepare(current).forEach(g=>working.add(g));
    active=true;root.classList.add("site-pointer-active");start();
  };
  document.addEventListener("pointermove",onPointer,{passive:true});
  document.documentElement.addEventListener("pointerenter",onPointer,{passive:true});
  document.documentElement.addEventListener("pointerleave",leave);
  // Keep the effect attached to the current viewport position while scrolling.
  let scrollFrame=0;
  window.addEventListener("scroll",()=>{
    if(!active||!allowed()||scrollFrame)return;
    scrollFrame=requestAnimationFrame(()=>{
      scrollFrame=0;if(!active||!allowed())return;
      const target=document.elementFromPoint(x,y);
      if(!target||target.closest("#hero-interactive")){leave();return;}
      const candidate=target.closest(headingSelector);
      current=candidate&&!candidate.closest("a,button,label,input,textarea,select")?candidate:null;
      if(current)prepare(current).forEach(g=>working.add(g));
      start();
    });
  },{passive:true});
  window.addEventListener("resize",()=>{reset();resize();});
  window.addEventListener("blur",reset);
  const sync=()=>{if(!allowed())reset();};reduce.addEventListener?.("change",sync);fine.addEventListener?.("change",sync);document.addEventListener("visibilitychange",sync);
  document.addEventListener("portfolio-motion-change",sync);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)reset();else resize();});
  window.addEventListener("pagehide",reset);
  window.addEventListener("focus",()=>{if(allowed()){reset();resize();}});
  window.addEventListener("pageshow",()=>{reset();resize();});
  resize();
});
