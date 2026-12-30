---
name: draw
description: Sketch it and Claude builds it
when_to_use: The user says just "draw", or wants to sketch, draw or wireframe something themselves for Claude to see or build. Not for asking Claude to make a picture, chart or diagram.
license: MIT
metadata:
  author: madebypaul
---

A drawing pad opens in the chat, the user draws on it, and you build what they drew.

What they typed with the command, if anything: $ARGUMENTS

## Open the pad

Call the tool named `show_widget` (for example `mcp__visualize__show_widget`, loaded or deferred) once, with the title `draw`. Its `widget_code` is the code block under "The pad", copied character for character. The pad is finished, so call `read_me` first only if `show_widget` refuses without it. Write nothing before the pad.

Then say only: "Press Send when you want me to see it." End your turn.

If you have no `show_widget`, say the pad needs the Claude desktop app, and offer to build from a photo or screenshot of a sketch. Never open a website, a local server, an artifact or a browser tab instead.

## When the drawing arrives

Send puts the drawing in the user's message box as `drawing.png`, and they send it like any message. Done only puts the pen away: it does not mean send.

- With the picture alone, or with words about what to make: build it.
- With a question, such as "what do you think": answer it in a line or two and do not build yet.
- If it is already built, a new picture is the next round: change what is different.
- If they say it is ready and no picture came, ask them to press Send on the pad.

The pad stays in the chat. Open another one only when they ask.

## Read the drawing

- Follow the layout, order and proportions, not the wobble: rough lines mean straight, evenly spaced ones.
- Words are real. Use them exactly, fixing only obvious slips.
- Squiggles are placeholder text. A box with an X or a small scene is an image.
- Arrows and notes are instructions, such as "goes to page 2" or "make this blue". Do them, do not draw them.
- Areas filled with a colour want that colour. Line and highlighter colours only tell parts apart. The pen starts on red.
- The plain dark or light background is only the paper.
- A screenshot or photo with marks on it means: change this, where it is marked.
- What the user typed or said wins over the drawing.

## Build it

Do not describe the drawing back. In a project, build with its own framework, components and styles. Otherwise make one self-contained HTML file. Make it look finished, with buttons, inputs and links that work. If it is not a screen, make what it is: a game, a logo, a floor plan. Ask one short question only if you cannot tell at all.

Look at the result once, compare it with the sketch and fix what does not match. Then show it with one short line. They can change the drawing and press Send again.

## The pad

```html
<style>
#p{--paper:#fcfbf9;--dot:#dedbd2;--bar:#fff;--edge:#e4e1d8;--text:#1f1e1d;--soft:#6b6963;--on:#efece4;--go:#c15f3c;position:relative;aspect-ratio:1;max-width:760px;margin:0 auto;overflow:hidden;border:1px solid var(--edge);border-radius:16px;background:radial-gradient(var(--dot) 1px,transparent 1.2px) 0 0/24px 24px var(--paper);color:var(--text);font:14px/1.4 system-ui;user-select:none}
#p.dark{--paper:#1b1a19;--dot:#35332f;--bar:#272624;--edge:#3b3935;--text:#f0eee6;--soft:#a5a299;--on:#3d3a35}
#c{position:absolute;inset:0;width:100%;height:100%;outline:0;touch-action:none;cursor:crosshair}
#p textarea{position:absolute;margin:0;padding:0;border:0;outline:0;resize:none;overflow:hidden;background:none;line-height:1.4;font-family:system-ui;white-space:pre;field-sizing:content;min-width:160px}
#bar{position:absolute;left:50%;bottom:14px;transform:translateX(-50%);padding:6px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;width:max-content;max-width:calc(100% - 12px)}
#bar,#looks{box-sizing:border-box;background:var(--bar);border:1px solid var(--edge);border-radius:16px;box-shadow:0 6px 24px #0002}
#looks{position:absolute;left:50%;bottom:calc(100% + 8px);transform:translateX(-50%);padding:6px;display:grid;justify-items:center}
#looks[hidden]{display:none}#looks div{display:flex;align-items:center}
#p button,#p label{all:unset;box-sizing:border-box;cursor:pointer;height:34px;min-width:32px;display:grid;place-items:center;border-radius:10px;color:var(--soft);position:relative}
#p button:hover{color:var(--text)}#p#p .on{background:var(--on);color:var(--text)!important}
#p button:disabled{opacity:.35;pointer-events:none}#p button:focus-visible{outline:2px solid var(--go)}
#p svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
#p b{width:14px;height:14px;border-radius:50%;background:currentColor}
#bar i{width:1px;height:20px;margin:0 5px;background:var(--edge)}
#p label input{position:absolute;inset:0;opacity:0;width:100%;height:100%;cursor:pointer}
#see{width:200px;margin:8px;accent-color:var(--go)}
#p #done,#p #send{padding:0 14px;margin-left:6px;font-weight:600;background:var(--on);color:var(--text)}#p #send{background:var(--go);color:#fff}
#p #big{position:absolute;top:12px;right:12px;padding:0;width:34px;background:var(--bar)}
.look #c{cursor:default}.look #bar{left:auto;right:14px;transform:none}.look #bar>:not(#done,#send){display:none}
</style>
<div id="p"><canvas id="c" tabindex="0" aria-label="Draw"></canvas><div id="bar"><div id="looks" hidden><div></div><div></div><div></div><input id="see" type="range" min="10" max="100" value="100" title="See-through"></div></div></div>
<script>
(()=>{const $=i=>document.getElementById(i),p=$('p'),c=$('c'),bar=$('bar'),looks=$('looks'),R=Math.max(2,devicePixelRatio||1);
const x=c.getContext('2d'),b=document.createElement('canvas').getContext('2d'),l=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
l.fillStyle=getComputedStyle(document.body).color;l.fillRect(0,0,1,1);const dark=l.getImageData(0,0,1,1).data[0]>128;p.classList.toggle('dark',dark);
const T={select:['Move','v','M6 4l12.5 7.5-5.5 1.3L10 18z'],pen:['Pen','p','M4 20l1-4L16.5 4.5a2.1 2.1 0 013 3L8 19z'],marker:['Highlighter','h','M9.5 12L16 4l4.5 3.7L14 15.7zM9.5 12l-1 3.5L7 17.5h5l2-1.8M4 21h16'],eraser:['Eraser','e','M8 19l-4-4a1.5 1.5 0 010-2l8.5-8.5a1.5 1.5 0 012 0l5 5a1.5 1.5 0 010 2L12 19zM8 19h12M8.5 9l6.5 6.5'],line:['Line','l','M5 19L19 5'],arrow:['Arrow','a','M5 19L19 5M10 5h9v9'],box:['Box','b','M6 5h12a2 2 0 012 2v10a2 2 0 01-2 2H6a2 2 0 01-2-2V7a2 2 0 012-2z'],circle:['Circle','o','M4 12a8 8 0 0116 0 8 8 0 01-16 0'],text:['Text','t','M5 7V5h14v2M12 5v14M9 19h6']};
const C=dark?['#ffffff','#98958c','#ff4d4d','#f5cf4d','#62cf90','#74abff','#b794ff','#ff8ac4']:['#111111','#8a877f','#e03131','#e0a800','#1f8a4c','#2a6fdb','#8250df','#d6408f'];
let S=[],U=[],Y=[],cur,sel,drag,edit,raf,tool='pen',base=C[2],hex=base,size=1,fill=0,see=1,done=false;
const free=k=>k=='pen'||k=='marker';
// Left, top, width, height of a thing on the paper
const edge=q=>{if(q.k=='text'){l.font=q.w+'px system-ui';const s=q.t.split('\n');return[...q.a[0],Math.max(...s.map(v=>l.measureText(v).width)),s.length*1.4*q.w]}
const X=q.a.map(v=>v[0]),Z=q.a.map(v=>v[1]),m=q.w/2,L=Math.min(...X)-m,t=Math.min(...Z)-m;return[L,t,Math.max(...X)+m-L,Math.max(...Z)+m-t]};
const paint=(g,q)=>{const a=q.a,[X,Z]=a[0],[e,f]=a.at(-1);g.strokeStyle=g.fillStyle=q.c;g.lineWidth=q.w;g.lineCap=g.lineJoin='round';
if(q.k=='pic')return g.drawImage(q.m,...edge(q));
if(q.k=='text'){g.font=q.w+'px system-ui';const m=g.measureText('x'),y=(1.4*q.w+m.fontBoundingBoxAscent-m.fontBoundingBoxDescent)/2;return q.t.split('\n').forEach((s,i)=>g.fillText(s,X,Z+y+i*1.4*q.w))}
g.beginPath();const w=Math.abs(e-X),h=Math.abs(f-Z);
if(q.k=='box')g.roundRect(Math.min(X,e),Math.min(Z,f),w,h,Math.min(8,w/2,h/2));else if(q.k=='circle')g.ellipse((X+e)/2,(Z+f)/2,w/2,h/2,0,0,7);
else{g.moveTo(X,Z);for(let i=1;i<a.length-1;i++)g.quadraticCurveTo(...a[i],(a[i][0]+a[i+1][0])/2,(a[i][1]+a[i+1][1])/2);g.lineTo(e+.01,f);
if(q.k=='arrow')for(const d of[-2.6,2.6]){const r=Math.atan2(f-Z,e-X)+d,n=8+q.w*2.5;g.moveTo(e,f);g.lineTo(e+n*Math.cos(r),f+n*Math.sin(r))}}
if(q.f&&(q.k=='box'||q.k=='circle')){g.globalAlpha=q.f>1?1:.25;g.fill();g.globalAlpha=1}g.stroke()};
// One thing on its own layer, minus what was rubbed out
const lay=q=>{l.clearRect(0,0,c.width,c.height);paint(l,q);l.globalCompositeOperation='destination-out';(q.cuts||[]).forEach(u=>paint(l,u));l.globalCompositeOperation='source-over'};
const copy=(g,s)=>{g.save();g.setTransform(1,0,0,1,0,0);g.drawImage(s.canvas,0,0);g.restore()};
const put=(g,q)=>{const m=q.k=='marker';if(!q.cuts&&q.o==1&&!m)return paint(g,q);lay(q);g.save();g.globalAlpha=m?q.o*.45:q.o;if(m)g.globalCompositeOperation=dark?'screen':'multiply';copy(g,l);g.restore()};
const show=()=>{x.clearRect(0,0,c.width,c.height);copy(x,b);if(cur?.rub){x.globalCompositeOperation='destination-out';paint(x,cur);x.globalCompositeOperation='source-over'}else if(cur)put(x,cur);
if(sel){const[L,t,w,h]=edge(sel);x.strokeStyle=x.fillStyle='#c15f3c';x.lineWidth=1.5;x.strokeRect(L-6,t-6,w+12,h+12);x.beginPath();x.arc(L+w+6,t+h+6,5,0,7);x.fill()}};
const full=()=>{raf=0;b.clearRect(0,0,c.width,c.height);S.forEach(q=>q!==edit&&put(b,q));show()},all=()=>{$('undo').disabled=!U.length;$('redo').disabled=!Y.length;$('clear').disabled=$('send').disabled=!S.length;raf||=requestAnimationFrame(full)};
const keep=()=>{U.push(S);Y=[]},undo=()=>{if(U.length)Y.push(S),S=U.pop(),sel=null,all()},redo=()=>{if(Y.length)U.push(S),S=Y.pop(),sel=null,all()};
const swap=n=>{S=S.map(o=>o===sel?n:o);sel=n;all()},tune=o=>{if(sel)keep(),swap({...sel,...o})};
const bend=(q,f,k=1)=>({...q,a:q.a.map(f),w:q.k=='text'?q.w*k:q.w,cuts:q.cuts?.map(u=>({...u,a:u.a.map(f),w:u.w*k}))});
const hit=v=>S.findLast(q=>{const[L,t,w,h]=edge(q);if(v[0]<L-7||v[1]<t-7||v[0]>L+w+7||v[1]>t+h+7)return;lay(q);return l.getImageData((v[0]-7)*R,(v[1]-7)*R,14*R,14*R).data.some((n,i)=>i%4==3&&n>30)});
const at=e=>{const r=c.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]};
const write=v=>{const o=hit(v),old=o?.k=='text'?o:null,w=old?old.w:[16,22,34][size],a=old?old.a:[[v[0],v[1]-w*.7]],t=document.createElement('textarea');
Object.assign(t.style,{left:a[0][0]+'px',top:a[0][1]+'px',fontSize:w+'px',color:old?old.c:hex});t.value=old?old.t:'';t.spellcheck=false;edit=old;all();p.append(t);t.focus();
t.onkeydown=e=>{e.stopPropagation();if(e.key=='Escape')c.focus()};
t.onblur=()=>{t.onblur=null;const s=t.value.trimEnd();t.remove();edit=null;if(s!=(old?.t||'')){keep();S=S.filter(q=>q!==old);if(s)S=[...S,{k:'text',c:hex,o:see,...old,a,w,t:s}]}all()}};
c.onmousedown=e=>e.preventDefault();
c.onpointerdown=e=>{if(done||e.button)return;c.focus();looks.hidden=true;c.setPointerCapture(e.pointerId);const v=at(e);if(tool=='text')return write(v);
if(tool=='select'){const g=sel&&edge(sel),k=g&&Math.hypot(g[0]+g[2]+6-v[0],g[1]+g[3]+6-v[1])<14;if(!k)sel=hit(v);drag=sel&&{v,q:sel,k};return show()}
cur=tool=='eraser'?{k:'pen',rub:1,c:'#000',w:[10,24,48][size],a:[v]}:{k:tool,a:[v],c:hex,w:[2.5,4.5,9][size]*(tool=='marker'?4:1),o:see,f:fill};show()};
c.onpointermove=e=>{const v=at(e);if(drag){const q=drag.q,[L,t]=edge(q),d=drag.v;if(!drag.on)keep(),drag.on=1;const k=drag.k&&Math.max(.1,Math.hypot(v[0]-L,v[1]-t)/Math.hypot(d[0]-L,d[1]-t));return swap(bend(q,z=>k?[L+(z[0]-L)*k,t+(z[1]-t)*k]:[z[0]+v[0]-d[0],z[1]+v[1]-d[1]],k||1))}
if(!cur)return;if(free(cur.k)){const m=e.getCoalescedEvents?.()||[];for(const o of m.length?m:[e])cur.a.push(at(o))}
else{const[X,Z]=cur.a[0];let w=v[0]-X,h=v[1]-Z;if(e.shiftKey){if(cur.k=='box'||cur.k=='circle'){const n=Math.max(Math.abs(w),Math.abs(h));w=n*Math.sign(w);h=n*Math.sign(h)}else{const r=Math.round(Math.atan2(h,w)*4/Math.PI)*Math.PI/4,n=Math.hypot(w,h);w=n*Math.cos(r);h=n*Math.sin(r)}}cur.a[1]=[X+w,Z+h]}show()};
c.onpointerup=c.onpointercancel=()=>{const q=cur;cur=drag=null;if(!q)return;if(q.rub){const[L,t,w,h]=edge(q),on=o=>{const[A,B,D,E]=edge(o);return A<L+w&&L<A+D&&B<t+h&&t<B+E};if(S.some(on))keep(),S=S.map(o=>on(o)?{...o,cuts:[...o.cuts||[],q]}:o)}else if(free(q.k)||q.a[1])keep(),S=[...S,q];all()};
const add=(to,name,html,fn,id)=>{const n=document.createElement('button');n.title=n.ariaLabel=name;n.innerHTML=html;n.onclick=()=>fn(n);if(id)n.id=id;to.append(n);return n},svg=d=>`<svg viewBox="0 0 24 24"><path d="${d}"/></svg>`,dot=(h,s=14)=>`<b style="background:${h};width:${s}px;height:${s}px"></b>`;
const [hues,shades,sizes]=looks.children,mark=(to,n)=>{for(const o of to.children)o.classList.remove('on');n?.classList.add('on')};
const use=k=>{tool=k;if(k!='select')sel=null;mark(bar,$('t-'+k));c.style.cursor={select:'default',text:'text'}[k]||'';show()};
const mix=(h,k)=>'#'+[1,3,5].map(i=>{const n=parseInt(h.slice(i,i+2),16);return Math.round(k>0?n+(255-n)*k:n*(1+k)).toString(16).padStart(2,'0')}).join('');
const ink=(h,n)=>{hex=h;$('look').innerHTML=dot(h);if(n)mark(shades,n)},hue=(h,n)=>{base=h;mark(hues,n);shades.replaceChildren();[-.6,-.3,0,.35,.65].forEach(k=>{const s=mix(h,k),m=add(shades,'Shade',dot(s),m=>{ink(s,m);tune({c:s})});if(!k)ink(s,m)})};
for(const k in T)add(bar,T[k][0],svg(T[k][2]),()=>use(k),'t-'+k);
const file=document.createElement('input');file.type='file';file.accept='image/*';file.onchange=()=>pic(file.files[0]);
const pic=f=>f&&createImageBitmap(f).then(m=>{const k=Math.min(1,p.clientWidth*.6/m.width,p.clientHeight*.6/m.height),w=m.width*k,h=m.height*k,X=(p.clientWidth-w)/2,Z=(p.clientHeight-h)/2-20,q={k:'pic',m,o:1,w:0,a:[[X,Z],[X+w,Z+h]]};keep();S=[...S,q];use('select');sel=q;all()}).catch(()=>{});
add(bar,'Picture',svg('M4 5h16v14H4zM4.5 17L9 12.5l3 3 3-3 4.5 4.5M9 9h.01'),()=>{file.value='';file.click()});
bar.append(document.createElement('i'));add(bar,'Color and size','',()=>looks.hidden=!looks.hidden,'look');
C.forEach(h=>add(hues,'Color',dot(h),n=>{hue(h,n);tune({c:hex})}));const any=document.createElement('label');any.title='Any color';any.innerHTML=dot('conic-gradient(#e5484d,#f5d90a,#30a46c,#0091ff,#8e4ec6,#e5484d)')+'<input type="color">';any.lastChild.oninput=e=>hue(e.target.value,any);any.lastChild.onchange=()=>tune({c:hex});hues.append(any);
[4,9,16].forEach((s,i)=>{const n=add(sizes,['Thin','Medium','Thick'][i],dot('currentColor',s),n=>{size=i;mark(sizes,n)},'s'+i);if(i==1)n.classList.add('on')});
const F=add(sizes,'Fill: empty, tinted or solid',svg(T.box[2]),()=>{fill=(fill+1)%3;F.firstChild.style.fill=fill?'currentColor':'none';F.firstChild.style.fillOpacity=fill>1?1:.3;tune({f:fill})});
$('see').oninput=e=>see=e.target.value/100;$('see').onchange=()=>tune({o:see});
add(bar,'Undo',svg('M9 6L4.500 10.5 9 15M4.500 10.500H14a5 5 0 010 10h-2'),undo,'undo');add(bar,'Redo',svg('M15 6l4.500 4.500L15 15M19.500 10.500H10a5 5 0 000 10h2'),redo,'redo');add(bar,'Clear',svg('M5 7h14M10 7V4.500h4V7M7 7l1 12.500h8L17 7'),()=>{keep();S=[];sel=null;all()},'clear');
add(bar,'Done','Done',n=>{done=!done;sel=null;looks.hidden=true;p.classList.toggle('look',done);n.textContent=n.title=n.ariaLabel=done?'Draw':'Done';show()},'done');
// Puts the drawing in the message box as a picture. The user sends it.
add(bar,'Send','Send',()=>{const g=document.createElement('canvas').getContext('2d');g.canvas.width=c.width;g.canvas.height=c.height;g.fillStyle=dark?'#1b1a19':'#fcfbf9';g.fillRect(0,0,c.width,c.height);g.setTransform(R,0,0,R,0,0);S.forEach(q=>put(g,q));
const d=atob(g.canvas.toDataURL().split(',')[1]);window.app?.attachFiles?.([new File([Uint8Array.from(d,z=>z.charCodeAt(0))],'drawing.png',{type:'image/png'})])},'send');
p.onkeydown=e=>{const k=e.key.toLowerCase();if(done)return;if(e.ctrlKey||e.metaKey){if(k=='z'||k=='y')e.preventDefault(),(k=='y'||e.shiftKey?redo:undo)()}else if((k=='delete'||k=='backspace')&&sel)keep(),S=S.filter(o=>o!==sel),sel=null,all();else for(const n in T)if(T[n][1]==k)use(n)};
document.addEventListener('paste',e=>{const f=[...e.clipboardData.files].find(f=>f.type.startsWith('image/'));if(f&&!done)pic(f)});
// Fits the paper to its box. The drawing grows and shrinks with it
let was;const fit=()=>{const w=p.clientWidth,r=w/(was||w);if(w<9)return all();was=w;if(r!=1){p.querySelector('textarea')?.blur();cur=drag=sel=null;const m=new Map,big=q=>m.get(q)||(m.set(q,{...q,a:q.a.map(z=>[z[0]*r,z[1]*r]),w:q.w*r,cuts:q.cuts?.map(big)}),m.get(q)),on=s=>s.map(big);S=on(S);U=U.map(on);Y=Y.map(on)}
for(const g of[x,b,l])g.canvas.width=w*R,g.canvas.height=p.clientHeight*R,g.setTransform(R,0,0,R,0,0);all();full()};
// Opens the pad beside the chat, or puts it back
let wide=false;const big=add(p,'Expand','',()=>window.app?.requestDisplayMode?.({mode:wide?'inline':'fullscreen'}).then(o=>face(o?.mode),()=>{}),'big'),face=m=>{if(m)wide=m!='inline';big.innerHTML=svg(wide?'M14 5v5h5M20 4l-6 6M10 19v-5H5M4 20l6-6':'M14 4h6v6M20 4l-7 7M10 20H4v-6M4 20l7-7');big.title=big.ariaLabel=wide?'Shrink':'Expand'};face();
addEventListener('message',e=>face(e.data?.params?.displayMode));
fit();new ResizeObserver(()=>c.width==Math.floor(p.clientWidth*R)||fit()).observe(p);hue(C[2],hues.children[2]);use('pen')})()
</script>
```
