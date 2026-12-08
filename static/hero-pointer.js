"use strict";
document.addEventListener("DOMContentLoaded",()=>{
  const area=document.getElementById("hero-interactive"),canvas=document.getElementById("hero-pointer-canvas"),root=document.documentElement;
  if(!area||!canvas)return;
  const ctx=canvas.getContext("2d"),fine=window.matchMedia("(hover: hover) and (pointer: fine)"),reduce=window.matchMedia("(prefers-reduced-motion: reduce)");
  const glyphs=[...area.querySelectorAll(".hero-letter")].map(el=>({el,x:0,y:0,r:0}));
  if(!ctx)return;
  let w=0,h=0,raf=0,active=false,x=0,y=0,lastX=0,lastY=0,particles=[],lastTime=0,visible=true;
  const allowed=()=>fine.matches&&!reduce.matches&&!root.classList.contains("motion-paused")&&!document.hidden&&visible;
  const cap=(v,min,max)=>Math.max(min,Math.min(max,v));
  function resize(){const rect=area.getBoundingClientRect();w=Math.round(rect.width);h=Math.round(rect.height);if(!w||!h)return;const dpr=Math.min(window.devicePixelRatio||1,2);canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);}
  function reset(){active=false;cancelAnimationFrame(raf);raf=0;particles=[];area.classList.remove("pointer-active");area.style.setProperty("--pointer-glow","0");ctx.clearRect(0,0,w,h);for(const g of glyphs){g.x=g.y=g.r=0;g.el.classList.remove("pointer-hot");for(const key of ["--letter-x","--letter-y","--letter-r","--letter-glow"])g.el.style.removeProperty(key);}}
  function start(){if(!raf&&allowed()){lastTime=0;raf=requestAnimationFrame(tick);}}
  function tick(now){
    raf=0;if(!allowed()){reset();return;}const dt=lastTime?Math.min((now-lastTime)/16.67,2):1;lastTime=now;
    const rect=area.getBoundingClientRect();let settling=false;
    const boxes=glyphs.map(g=>g.el.getBoundingClientRect());
    for(const [i,g] of glyphs.entries()){
      const r=boxes[i],cx=r.left-rect.left+r.width/2-g.x,cy=r.top-rect.top+r.height/2-g.y,dx=x-cx,dy=y-cy,dist=Math.hypot(dx,dy),power=active?Math.max(0,1-dist/132):0;
      const tx=cap(dx*.16*power,-12,12),ty=cap(dy*.16*power,-10,10),tr=cap(dx*.11*power,-6,6);
      const moving=Math.abs(tx-g.x)+Math.abs(ty-g.y)+Math.abs(tr-g.r)>.08;
      g.x=moving?g.x+(tx-g.x)*.19:tx;g.y=moving?g.y+(ty-g.y)*.19:ty;g.r=moving?g.r+(tr-g.r)*.19:tr;
      if(moving)settling=true;
      g.el.style.setProperty("--letter-x",g.x.toFixed(2)+"px");g.el.style.setProperty("--letter-y",g.y.toFixed(2)+"px");g.el.style.setProperty("--letter-r",g.r.toFixed(2)+"deg");g.el.style.setProperty("--letter-glow",(power*9).toFixed(1)+"px");
      g.el.classList.toggle("pointer-hot",power>.48);
    }
    ctx.clearRect(0,0,w,h);const dark=root.dataset.colorMode==="dark",rgb=dark?"109,229,206":"0,128,105";
    for(const p of particles){p.life-=dt*.024;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=.018*dt;if(p.life<=0)continue;
      ctx.globalAlpha=p.life*.6;ctx.strokeStyle="rgb("+rgb+")";ctx.fillStyle=ctx.strokeStyle;ctx.lineWidth=1.15;
      if(p.kind===0){ctx.beginPath();ctx.moveTo(p.x-3,p.y);ctx.lineTo(p.x,p.y+3);ctx.lineTo(p.x+6,p.y-4);ctx.stroke();}
      else if(p.kind===1){ctx.strokeRect(p.x-2,p.y-2,4,4);}
      else{ctx.beginPath();ctx.arc(p.x,p.y,1.6,0,Math.PI*2);ctx.fill();}
    }
    ctx.globalAlpha=1;particles=particles.filter(p=>p.life>0);
    if(settling||particles.length)raf=requestAnimationFrame(tick);else if(!active)reset();
  }
  const onPointer=e=>{
    if(e.pointerType!=="mouse"||!allowed())return;
    const r=area.getBoundingClientRect();x=cap(e.clientX-r.left,0,w);y=cap(e.clientY-r.top,0,h);
    const distance=Math.hypot(x-lastX,y-lastY);
    if(!active||distance>7){for(let i=0;i<3;i++){const a=Math.random()*Math.PI*2;particles.push({x,y,vx:Math.cos(a)*(.5+Math.random()*1.3),vy:Math.sin(a)*(.5+Math.random()*1.3),life:1,kind:i});}if(particles.length>48)particles.splice(0,particles.length-48);lastX=x;lastY=y;}
    active=true;area.classList.add("pointer-active");area.style.setProperty("--pointer-x",x+"px");area.style.setProperty("--pointer-y",y+"px");area.style.setProperty("--pointer-glow","1");start();
  };
  area.addEventListener("pointermove",onPointer,{passive:true});
  area.addEventListener("pointerenter",onPointer,{passive:true});
  area.addEventListener("pointerleave",()=>{active=false;area.style.setProperty("--pointer-glow","0");area.classList.remove("pointer-active");start();});
  if("ResizeObserver" in window)new ResizeObserver(resize).observe(area);else window.addEventListener("resize",resize);
  if("IntersectionObserver" in window)new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(!visible)reset();},{threshold:0}).observe(area);
  const sync=()=>{if(!allowed())reset();};
  reduce.addEventListener?.("change",sync);fine.addEventListener?.("change",sync);document.addEventListener("visibilitychange",sync);
  document.addEventListener("portfolio-motion-change",sync);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)reset();else resize();});
  window.addEventListener("blur",reset);window.addEventListener("pagehide",reset);
  window.addEventListener("focus",()=>{if(allowed()){reset();resize();}});
  window.addEventListener("pageshow",()=>{reset();resize();});
  resize();
});
