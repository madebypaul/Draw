---
name: draw
description: A clean, simple drawing pad built into your Claude chat
when_to_use: The user says just "draw", or wants to sketch, draw or wireframe something themselves for Claude to see or build. Not for asking Claude to make a picture, chart or diagram.
model: haiku
effort: low
license: MIT
metadata:
  author: madebypaul
---

A drawing pad opens in the chat, the user draws on it, and you build what they drew.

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
#pad{position:relative;max-width:760px;margin:auto;padding:1px;overflow:clip;border-radius:16px;background:#8888;accent-color:#c15f3c}
#art{display:block;width:100%;touch-action:none;cursor:crosshair;background:var(--surface-1);mask:radial-gradient(#0000 1px,#000 0) 0 0/24px 24px}
#bar{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;margin-top:1px;padding:5px;background:var(--surface-1)}
@media(min-width:680px){#bar{position:absolute;inset:auto 0 14px;width:max-content;max-width:calc(100% - 40px);margin:auto;border:1px solid #8884;border-radius:16px}}
#bar button{all:unset;border:0!important;padding:0 7px!important;font-size:14px;line-height:34px;border-radius:10px}
#bar .ti{font:19px/34px tabler-icons!important}
#bar [aria-pressed=true]{background:#8883!important}
#bar input{width:50px}
#Words{all:unset;position:absolute;width:50%;border-bottom:2px dashed}
#Words[hidden]{display:none}
#bar #Color{all:unset;width:22px;height:22px}
::-webkit-color-swatch{border:0;border-radius:9px}
[inert]~* :nth-last-child(n+3){display:none!important}
#bar :focus-visible{outline:2px solid!important}
</style>
<div id=pad><canvas id=art width=1200 height=1200></canvas><input id=Words hidden><div id=bar><input id=Color type=color value=#f04444><input id=Size type=range min=3 max=25 value=8><button id=Pen class="ti ti-pencil"><button id=Highlighter class="ti ti-highlight"><button id=Eraser class="ti ti-eraser"><button id=Line class="ti ti-line"><button id=Arrow class="ti ti-arrow-up-right"><button id=Box class="ti ti-square"><button id=Circle class="ti ti-circle"></button><button id=Type class="ti ti-typography"></button><button id=Picture class="ti ti-photo" onclick=file.showPicker()><input id=file type=file accept=image/* hidden><button id=Undo class="ti ti-arrow-back-up" onclick=go(-1)><button id=Redo class="ti ti-arrow-forward-up" onclick=go(1)><button id=Clear class="ti ti-trash" onclick=wipe()><button id=Expand class="ti ti-arrows-diagonal" onclick="app.requestDisplayMode({mode:(wide^=1)?'fullscreen':'inline'})"><button onclick="textContent=(art.inert^=1)?'Draw':'Done'">Done<button style=background:#c15f3c;color:#fff onclick="art.toBlob(b=>app.attachFiles([new File([b],'drawing.png',{type:'image/png'})]))">Send</div></div>
<script>
var shots=[],i=-1,on=Pen,wide,down,x,y,
g=art.getContext('2d'),paper=getComputedStyle(art).backgroundColor,
save=()=>{shots[++i]=g.getImageData(0,0,1200,1200);shots.length=i+1;if(i>30)shots.shift(i--)},
go=n=>{if(shots[i+n])i+=n;g.putImageData(shots[i],0,0)},
wipe=()=>{g.fillStyle=paper;g.fillRect(0,0,1200,1200);save()},
put=async f=>{
if(!f||art.inert)return;
Picture.className='ti ti-photo-off';
const p=await createImageBitmap(f),k=Math.min(1200/p.width,1200/p.height),w=p.width*k,h=p.height*k;
g.imageSmoothingQuality='high';
g.drawImage(p,(1200-w)/2,(1200-h)/2,w,h);save();
Picture.className='ti ti-photo'};
file.onchange=()=>{put(file.files[0]);file.value=''};
document.onpaste=e=>{if(document.activeElement!=Words)put(e.clipboardData.files[0])};
ondragover=e=>e.preventDefault();
ondrop=e=>{e.preventDefault();put(e.dataTransfer.files[0])};
wipe();
for(const b of bar.querySelectorAll('.ti')){b.title=b.getAttribute('id');b.onclick??=()=>{on.ariaPressed=false;on=b;on.ariaPressed=true}}
Pen.onclick();
document.onkeydown=e=>{
const n={z:e.shiftKey?1:-1,y:1}[e.key.toLowerCase()];
if(Words.value||art.inert||!n||!(e.ctrlKey||e.metaKey))return;
e.preventDefault();go(n)};
place=()=>{
if(Words.hidden)return;
Words.hidden=true;
if(!Words.value)return;
g.font=Size.value*5+'px system-ui';g.fillStyle=Color.value;
g.fillText(Words.value,Math.max(0,Math.min(x,1200-g.measureText(Words.value).width)),y);Words.value='';save()};
Words.onblur=place;
Words.onkeydown=e=>{if(e.key=='Enter'&&!e.isComposing)place()};
art.onpointerdown=art.onpointermove=e=>{
if(e.type=='pointerdown'?down||e.button||on==Type:e.pointerId!=down)return;
const k=1200/art.clientWidth,X=e.offsetX*k,Y=e.offsetY*k;
if(e.type=='pointerdown'){
art.setPointerCapture(down=e.pointerId);
x=X;y=Y;
g.beginPath();g.moveTo(x,y);
g.lineCap=g.lineJoin='round';
g.lineWidth=Size.value*(on==Eraser||on==Highlighter?4:1);
g.strokeStyle=on==Eraser?paper:Color.value+(on==Highlighter?'66':'');
g.fillStyle=Color.value;
g.lineTo(x,y+.1)}
const W=X-x,H=Y-y;
go(0);
if(on.matches('#Eraser~*')){
g.beginPath();
if(on==Box)g.rect(x,y,W,H);
else if(on==Circle)g.ellipse(x+W/2,y+H/2,Math.abs(W/2),Math.abs(H/2),0,0,7);
else{g.moveTo(x,y);g.lineTo(X,Y)}
if(on==Arrow){g.translate(X,Y);g.rotate(Math.atan2(H,W));g.moveTo(-25,-20);g.lineTo(0,0);g.lineTo(-25,20);g.resetTransform()}
}else{g.quadraticCurveTo(x,y,x+W/2,y+H/2);x=X;y=Y}
g.stroke()};
art.onlostpointercapture=e=>{
if(e.pointerId!=down)return;
down=0;
if(!on.matches('#Eraser~*')){go(0);g.lineTo(x,y);g.stroke()}
save()};
art.onpointerup=e=>{
if(on!=Type||e.button)return;
place();
const k=1200/art.clientWidth,z=Size.value*5;
x=e.offsetX*k;y=Math.max(z,e.offsetY*k);
Words.setAttribute('style','left:'+x/k+'px;top:'+(y-z)/k+'px;font:'+z/k+'px/1.2 system-ui;color:'+Color.value);
Words.hidden=false;Words.focus()}
</script>
```
