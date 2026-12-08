"use strict";
document.addEventListener("DOMContentLoaded",()=>{
  const root=document.documentElement,stage=document.getElementById("crystal-stage"),canvas=document.getElementById("qa-crystal"),button=document.getElementById("crystal-motion"),progress=document.getElementById("reading-progress");
  if(!stage||!canvas||!button)return;
  const reduced=window.matchMedia("(prefers-reduced-motion: reduce)");
  let paused=reduced.matches,visible=true,raf=0,last=0,time=0,width=0,height=0,px=0,py=0,tx=0,ty=0;
  const ctx=canvas.getContext("2d",{alpha:true});
  const updateButton=()=>{root.classList.toggle("motion-paused",paused);button.querySelector("span").textContent=paused?"▶":"Ⅱ";button.title=paused?"Resume animations":"Pause animations";button.setAttribute("aria-pressed",String(paused));button.setAttribute("aria-label",paused?"Resume portfolio animations":"Pause portfolio animations");};
  const setPause=value=>{paused=value;updateButton();document.dispatchEvent(new Event("portfolio-motion-change"));if(paused){cancelAnimationFrame(raf);raf=0;if(ctx)draw();}else start();};
  button.addEventListener("click",()=>setPause(!paused));
  reduced.addEventListener?.("change",event=>setPause(event.matches));
  updateButton();
  root.classList.add("motion-enhanced");
  let scrollQueued=false;
  const updateProgress=()=>{const max=root.scrollHeight-window.innerHeight;if(progress)progress.style.transform="scaleX("+Math.max(0,Math.min(1,max>0?window.scrollY/max:0))+")";scrollQueued=false;};
  window.addEventListener("scroll",()=>{if(!scrollQueued){scrollQueued=true;requestAnimationFrame(updateProgress);}},{passive:true});
  window.addEventListener("resize",updateProgress);updateProgress();
  const scenes=document.querySelectorAll(".section-motion, .project-cover, .tech-marquee, .bug-visual, .about-visual, .contact-visual, .workflow-stages");
  if("IntersectionObserver" in window){
    const activeScenes=new IntersectionObserver(entries=>{for(const entry of entries)entry.target.classList.toggle("motion-active",entry.isIntersecting);},{threshold:0});
    scenes.forEach(el=>activeScenes.observe(el));
    const reveal=new IntersectionObserver(entries=>{for(const entry of entries){if(entry.isIntersecting){if(!paused)entry.target.classList.add("motion-revealed");reveal.unobserve(entry.target);}}},{threshold:.12});
    document.querySelectorAll("main>section:not(.hero)>h2, main>section:not(.hero)>.intro, .skill-card h3, .project-card-body h3, .feature .featured-brand").forEach(el=>reveal.observe(el));
    new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(visible)start();else{cancelAnimationFrame(raf);raf=0;}},{threshold:0}).observe(stage);
  }
  if(!("IntersectionObserver" in window))scenes.forEach(el=>el.classList.add("motion-active"));
  if(!ctx)return;
  // A deterministic triangulated crystal, projected and lit in software.
  const vertices=[],faces=[],N=12;
  vertices.push([0,-1.55,0]);
  const rings=[[-.83,.67],[-.12,1.02],[.60,.74],[1.02,.40]];
  rings.forEach(([y,r],j)=>{for(let i=0;i<N;i++){const a=2*Math.PI*i/N+j*.29;const wobble=1+.105*Math.sin(i*2.7+j*1.9);vertices.push([Math.cos(a)*r*wobble,y+.09*Math.sin(i*1.6+j),Math.sin(a)*r*wobble]);}});
  const bottom=vertices.length;vertices.push([0,1.55,0]);
  const index=(r,i)=>1+r*N+(i+N)%N;
  for(let i=0;i<N;i++){faces.push([0,index(0,i),index(0,i+1)]);for(let j=0;j<rings.length-1;j++){const a=index(j,i),b=index(j,i+1),c=index(j+1,i),d=index(j+1,i+1);if((i+j)%2)faces.push([a,b,c],[b,d,c]);else faces.push([a,b,d],[a,d,c]);}faces.push([index(rings.length-1,i),bottom,index(rings.length-1,i+1)]);}
  const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
  function rotate(v,ay,ax,az){let[x,y,z]=v;const cy=Math.cos(ay),sy=Math.sin(ay),cx=Math.cos(ax),sx=Math.sin(ax),cz=Math.cos(az),sz=Math.sin(az);[x,z]=[x*cy+z*sy,-x*sy+z*cy];[y,z]=[y*cx-z*sx,y*sx+z*cx];return[x*cz-y*sz,x*sz+y*cz,z];}
  function normal(a,b,c){const u=b.map((v,i)=>v-a[i]),v=c.map((x,i)=>x-a[i]);const n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const len=Math.hypot(...n)||1;return n.map(x=>x/len);}
  const dot=(a,b)=>a.reduce((sum,x,i)=>sum+x*b[i],0);
  function draw(){
    if(!width||!height)return;
    ctx.clearRect(0,0,width,height);
    const cx=width/2,cy=height/2,scale=Math.min(width*.33,height*.275),ay=time*.47+px*.8,ax=.27+py*.32+Math.sin(time*.62)*.14,az=-.12+Math.sin(time*.44)*.10;
    const glow=ctx.createRadialGradient(cx,cy,0,cx,cy,scale*2.1);glow.addColorStop(0,"rgba(43,154,132,.19)");glow.addColorStop(1,"rgba(43,154,132,0)");ctx.fillStyle=glow;ctx.fillRect(0,0,width,height);
    ctx.save();ctx.translate(cx,cy);ctx.rotate(-.37);ctx.strokeStyle="rgba(143,221,207,.15)";ctx.lineWidth=.7;ctx.beginPath();ctx.ellipse(0,0,scale*1.77,scale*.90,0,0,2*Math.PI);ctx.stroke();ctx.restore();
    const v=vertices.map(p=>rotate(p,ay,ax,az));
    const project=p=>{const k=4.8/(4.8-p[2]);return[cx+p[0]*scale*k,cy+p[1]*scale*k];};
    const projected=v.map(project);
    const polygons=faces.map((ids,i)=>{const p=ids.map(id=>v[id]),mid=p[0].map((_,j)=>(p[0][j]+p[1][j]+p[2][j])/3);let n=normal(...p);if(dot(n,mid)<0)n=n.map(x=>-x);return{ids,i,depth:mid[2],n};}).filter(f=>f.n[2]>-.08).sort((a,b)=>a.depth-b.depth);
    for(const f of polygons){
      const n=f.n,light=Math.max(0,dot(n,[-.48,-.60,.64])),rim=Math.pow(1-clamp(n[2],0,1),2),stripe=Math.pow(Math.max(0,dot(n,[.55,-.25,.79])),9);
      const reflection=.16+.18*Math.sin(f.i*2.39+time*.65)+light*.64+stripe*.7+rim*.25;
      const val=clamp(reflection,.04,1),warm=.5+.5*Math.sin(f.i*1.61+time*.28);
      const r=Math.round(13+val*(115+warm*89)),g=Math.round(26+val*201),b=Math.round(31+val*(179+warm*36));
      const a=projected[f.ids[0]],b2=projected[f.ids[1]],c=projected[f.ids[2]];
      ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b2);ctx.lineTo(...c);ctx.closePath();
      const grad=ctx.createLinearGradient(a[0],a[1],c[0]+.001,c[1]+.001);grad.addColorStop(0,"rgb("+r+","+g+","+b+")");grad.addColorStop(1,"rgb("+Math.round(r*.55)+","+Math.round(g*.66)+","+Math.round(b*.72)+")");
      ctx.fillStyle=grad;ctx.fill();ctx.strokeStyle="rgba(193,250,240,"+(.10+rim*.16+stripe*.18)+")";ctx.lineWidth=.65;ctx.stroke();
    }
    for(let i=0;i<13;i++){const a=i*2.399+time*.13,r=scale*(1.24+(i%4)*.16),x=cx+Math.cos(a)*r,y=cy+Math.sin(a)*r*.82;ctx.fillStyle="rgba(143,235,211,"+(.17+(i%3)*.1)+")";ctx.beginPath();ctx.arc(x,y,i%4===0?1.5:.75,0,Math.PI*2);ctx.fill();}
    stage.classList.add("canvas-ready");
  }
  function resize(){const rect=canvas.getBoundingClientRect();width=Math.round(rect.width);height=Math.round(rect.height);if(!width||!height)return;const ratio=Math.min(1.5,window.devicePixelRatio||1);canvas.width=Math.round(width*ratio);canvas.height=Math.round(height*ratio);ctx.setTransform(ratio,0,0,ratio,0,0);draw();}
  function frame(now){raf=0;if(paused||!visible||document.hidden)return;if(last&&now-last<30){raf=requestAnimationFrame(frame);return;}const elapsed=last?Math.min(.08,(now-last)/1000):0;last=now;time+=elapsed;px+=(tx-px)*.065;py+=(ty-py)*.065;draw();raf=requestAnimationFrame(frame);}
  function start(){if(!paused&&visible&&!document.hidden&&!raf){last=0;raf=requestAnimationFrame(frame);}}
  stage.addEventListener("pointermove",event=>{if(paused)return;const box=stage.getBoundingClientRect();tx=clamp((event.clientX-box.left)/box.width*2-1,-1,1);ty=clamp((event.clientY-box.top)/box.height*2-1,-1,1);});
  stage.addEventListener("pointerleave",()=>{tx=0;ty=0;});
  const suspend=()=>{cancelAnimationFrame(raf);raf=0;last=0;};
  const restore=()=>{if(!document.hidden){suspend();const rect=stage.getBoundingClientRect();visible=rect.bottom>0&&rect.top<window.innerHeight;resize();start();}};
  const visibility=()=>{root.classList.toggle("page-inactive",document.hidden);if(document.hidden)suspend();else restore();};
  document.addEventListener("visibilitychange",visibility);window.addEventListener("pagehide",suspend);window.addEventListener("pageshow",restore);window.addEventListener("focus",restore);visibility();
  if("ResizeObserver" in window)new ResizeObserver(resize).observe(canvas);else window.addEventListener("resize",resize);
  resize();start();
});
