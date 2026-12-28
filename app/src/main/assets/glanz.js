'use strict';
/* Alles, was sich bewegt. Läuft nur, solange die App offen ist, und lässt sich unter „Held“ abschalten. */
const wenig=matchMedia('(prefers-reduced-motion:reduce)');
const still=()=>{const w=localStorage.still;return w?w==='1':wenig.matches};
const ruhigSetzen=()=>document.body.classList.toggle('still',still());
const mitte=x=>{const r=x.getBoundingClientRect();return{x:r.left+r.width/2,y:r.top+r.height/2,b:r.width,h:r.height}};
const zz=(a,b)=>a+Math.random()*(b-a);
const flaeche=(id,z)=>{const c=document.createElement('canvas');c.id=id;c.setAttribute('aria-hidden','true');c.style.cssText=`position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:${z}`;document.body.prepend(c);return c};
const luft=flaeche('luft',0),vorn=flaeche('funken',9),lc=luft.getContext('2d'),vc=vorn.getContext('2d');
const mass=()=>{const d=Math.min(1.5,devicePixelRatio||1);for(const[c,k]of[[luft,lc],[vorn,vc]]){c.width=innerWidth*d;c.height=innerHeight*d;k.setTransform(d,0,0,d,0,0)}};
addEventListener('resize',mass);mass();

/* ---------- Funken, Staub und Münzen im Vordergrund ---------- */
let teile=[],funkt=false;
function wolke(x,y,o={}){if(still())return;const{n=40,farben=['#ffd68a','#ff8a4d','#e0591f'],kraft=7,schwer=.16,leben=60,gross=3,breit=10}=o;
  for(let i=0;i<n;i++){const w=Math.random()*6.283,k=Math.random()*kraft;teile.push({x:x+zz(-breit,breit),y:y+zz(-breit,breit),dx:Math.cos(w)*k,dy:Math.sin(w)*k-kraft*.35,l:leben*zz(.5,1),m:leben,g:zz(1,gross),f:farben[i%farben.length],s:schwer})}
  if(!funkt){funkt=true;requestAnimationFrame(funkenBild)}}
function funkenBild(){vc.clearRect(0,0,innerWidth,innerHeight);teile=teile.filter(t=>(t.l-=1)>0);
  for(const t of teile){t.x+=t.dx;t.y+=t.dy;t.dx*=.97;t.dy=t.dy*.97+t.s;vc.globalAlpha=Math.min(1,t.l/t.m*1.6);vc.fillStyle=t.f;vc.beginPath();vc.arc(t.x,t.y,t.g,0,6.283);vc.fill()}
  vc.globalAlpha=1;funkt=teile.length>0;if(funkt)requestAnimationFrame(funkenBild);else vc.clearRect(0,0,innerWidth,innerHeight)}
const schwebe=(h,css)=>{const d=document.createElement('div');d.className='schwebe';d.setAttribute('aria-hidden','true');d.innerHTML=h;d.style.cssText=css;document.body.append(d);return d};
function muenzen(von,n=5){const ziel=document.querySelector('.he.ich small');if(still()||!ziel)return;const a=mitte(von),z=mitte(ziel);
  for(let i=0;i<n;i++){const d=schwebe(bild('two-coins',22),`left:${a.x-11+zz(-16,16)}px;top:${a.y-11+zz(-10,10)}px;color:#ffd68a`);
    d.animate([{transform:'scale(.4)',opacity:0},{transform:`translate(${zz(-40,40)}px,${zz(-50,-20)}px) scale(1.1)`,opacity:1,offset:.3},{transform:`translate(${z.x-a.x}px,${z.y-a.y}px) scale(.6)`,opacity:.2}],{duration:zz(620,860),delay:i*55,easing:'ease-in-out',fill:'both'}).onfinish=()=>d.remove()}
  setTimeout(()=>document.querySelector('.he.ich')?.animate([{transform:'scale(1)'},{transform:'scale(1.04)'},{transform:'scale(1)'}],{duration:260}),820)}
/* Ein Wisch fegt die erledigte Quest vom Tisch */
function wegwischen(zeile){if(still()||!zeile)return;const r=zeile.getBoundingClientRect(),k=schwebe('',`left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px`),q=zeile.cloneNode(true);q.classList.remove('weg');q.style.margin=0;k.append(q);
  const b=schwebe(bild('magic-broom',58),`left:${r.left-50}px;top:${r.top+r.height/2-34}px;color:#ffd68a`),o={duration:430,easing:'ease-in',fill:'both'};
  q.animate([{clipPath:'inset(0 0 0 0)'},{clipPath:'inset(0 0 0 100%)'}],o).onfinish=()=>k.remove();
  b.animate([{transform:'rotate(-24deg)'},{transform:`translateX(${r.width+50}px) rotate(16deg)`}],o).onfinish=()=>b.remove();
  for(let i=1;i<5;i++)setTimeout(()=>wolke(r.left+r.width*i/5,r.bottom-10,{n:5,farben:['#cdb48d','#8f7752'],kraft:2,schwer:-.01,leben:34,gross:3}),i*85);
  muenzen(zeile.querySelector('.gold')||zeile)}

/* ---------- Bosse ---------- */
let bossBild='spiked-dragon-head';
function treffer(b){if(still())return;const x=document.querySelector('.bosskopf .drache svg,.bossk .mitte2 svg');if(!x||!b?.damage)return;const p=mitte(x),y=Math.max(90,p.y-20);
  x.animate([{transform:'none',filter:'brightness(1)'},{transform:'translateX(-13px) rotate(-3deg)',filter:'brightness(2.4)'},{transform:'translateX(11px) rotate(3deg)',filter:'brightness(1.5)'},{transform:'translateX(-6px)',filter:'brightness(1.1)'},{transform:'none',filter:'brightness(1)'}],{duration:440});
  wolke(p.x,y,{n:Math.min(70,14+b.damage),kraft:5+b.damage/14});
  const d=schwebe(`${b.combo?'<small>Kombo!</small>':''}−${b.damage}`,`left:${p.x-60}px;top:${y-30}px;width:120px`);d.classList.add('schaden');
  d.animate([{transform:'scale(.4)',opacity:0},{transform:'translateY(-18px) scale(1.25)',opacity:1,offset:.22},{transform:'translateY(-86px) scale(1)',opacity:0}],{duration:1350,easing:'ease-out',fill:'both'}).onfinish=()=>d.remove()}

/* ---------- Blätter: Sieg, Aufstieg, Truhe, Karte ---------- */
function glanzBlatt(){const x=document.querySelector('#blatt [data-fx]');if(!x||still())return;const da=()=>x.isConnected,f=x.dataset.fx;
  if(f==='zerfall'){for(let i=0;i<9;i++)setTimeout(()=>da()&&(p=>wolke(p.x+zz(-30,30),p.y+zz(-34,34),{n:16,farben:['#cdb48d','#8f7752','#ff8a4d'],kraft:4,schwer:.03,leben:70,gross:4}))(mitte(x)),120+i*85);
    setTimeout(()=>{if(da()){const p=mitte(x);wolke(p.x,p.y,{n:90,kraft:11,leben:80})}},960)}
  if(f==='stempel')setTimeout(()=>{if(da()){const p=mitte(x);wolke(p.x,p.y,{n:80,kraft:12});N.brumm()}},360);
  if(f==='truhe')setTimeout(()=>{if(da()){const p=mitte(x);wolke(p.x,p.y,{n:100,farben:['#ffd68a','#ecbd6c','#fff1d8'],kraft:13,schwer:.3,leben:85,gross:5})}},780)}
function karteAuf(b){if(still())return;const k=b.querySelector('.ka'),l=k?.classList.contains('l'),s=k?.classList.contains('s');if(!l&&!s)return;setTimeout(()=>{const p=mitte(b);wolke(p.x,p.y,{n:l?120:40,kraft:l?13:8,breit:60,leben:l?90:55})},320);if(l)b.classList.add('strahlt')}

/* ---------- Wetter im Hintergrund ---------- */
const WETTER={glut:18,schnee:42,regen:55,laub:13,sonne:20,mond:26};
let art='',flocken=[],blitz=0,naechster=0,zuletzt=0,takt=0;
function wetter(){ruhigSetzen();const o=S?.omens?.map(x=>x.id)||[],da=x=>o.includes(x),neu=still()?'':da('gewitter')?'gewitter':da('regen')?'regen':da('frost')?'schnee':da('sonne')?'sonne':da('vollmond')?'mond':S?.season==='laub'?'laub':'glut';
  if(neu===art)return;art=neu;flocken=Array.from({length:WETTER[neu==='gewitter'?'regen':neu]||0},()=>({x:Math.random(),y:Math.random(),t:Math.random(),w:Math.random()*6.283}));naechster=performance.now()+3500;lc.clearRect(0,0,innerWidth,innerHeight);if(neu&&!takt)takt=requestAnimationFrame(himmel)}
function himmel(z){if(!art||document.hidden){takt=0;lc.clearRect(0,0,innerWidth,innerHeight);return}takt=requestAnimationFrame(himmel);if(z-zuletzt<33)return;const d=Math.min(60,z-zuletzt)/1000,B=innerWidth,H=innerHeight;zuletzt=z;lc.clearRect(0,0,B,H);const s=z/1000;
  if(art==='sonne'){lc.save();lc.translate(B*.9,-30);for(let i=0;i<6;i++){lc.rotate(.3);lc.fillStyle=`rgba(255,205,110,${.035+.025*Math.sin(s*.6+i*2)})`;lc.beginPath();lc.moveTo(0,0);lc.lineTo(-H*.16,H*1.25);lc.lineTo(H*.05,H*1.25);lc.fill()}lc.restore()}
  if(art==='mond'){const g=lc.createRadialGradient(B*.84,H*.17,8,B*.84,H*.17,120);g.addColorStop(0,'rgba(240,240,220,.5)');g.addColorStop(.18,'rgba(225,225,205,.2)');g.addColorStop(1,'rgba(200,200,190,0)');lc.fillStyle=g;lc.fillRect(0,0,B,H*.5)}
  for(const f of flocken){const n=.4+f.t*.6;
    if(art==='schnee'){f.y+=d*.07*n;f.x+=Math.sin(s*.7+f.w)*d*.012;lc.fillStyle=`rgba(235,244,255,${.3+.45*f.t})`;kreis(f.x*B,f.y*H,1+2.2*f.t)}
    else if(art==='regen'||art==='gewitter'){f.y+=d*1.5*n;lc.strokeStyle=`rgba(160,190,220,${.12+.2*f.t})`;lc.lineWidth=1.2;lc.beginPath();lc.moveTo(f.x*B,f.y*H);lc.lineTo(f.x*B-3,f.y*H+15*n);lc.stroke()}
    else if(art==='laub'){f.y+=d*.05*n;f.x+=Math.sin(s*.6+f.w)*d*.05;lc.save();lc.translate(f.x*B,f.y*H);lc.rotate(s*.7*n+f.w);lc.scale(1,.35+.6*Math.abs(Math.sin(s+f.w)));lc.fillStyle=`rgba(${200+40*f.t|0},${90+60*f.t|0},40,.55)`;lc.beginPath();lc.ellipse(0,0,8*n,4.5*n,0,0,6.283);lc.fill();lc.restore()}
    else if(art==='mond'){lc.fillStyle=`rgba(255,250,225,${.12+.4*Math.abs(Math.sin(s*.5+f.w))})`;kreis(f.x*B,f.y*H*.6,.7+f.t)}
    else{f.y-=d*(art==='sonne'?.012:.045)*n;f.x+=Math.sin(s*.8+f.w)*d*.014;lc.fillStyle=`rgba(255,${art==='sonne'?215:125+50*f.t|0},${art==='sonne'?140:60},${(.2+.5*Math.abs(Math.sin(s*1.3+f.w)))*(art==='sonne'?.7:.8)})`;kreis(f.x*B,f.y*H,.8+1.5*f.t)}
    if(f.y>1.03){f.y=-.03;f.x=Math.random()}if(f.y<-.03){f.y=1.03;f.x=Math.random()}}
  /* Wetterleuchten: selten und sanft, damit es niemanden stört */
  if(art==='gewitter'){if(z>naechster){blitz=1;naechster=z+zz(9000,17000)}if(blitz>.02){lc.fillStyle=`rgba(205,220,255,${blitz*.16})`;lc.fillRect(0,0,B,H);blitz*=.9}}}
const kreis=(x,y,r)=>{lc.beginPath();lc.arc(x,y,r,0,6.283);lc.fill()};
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&art&&!takt){zuletzt=performance.now();takt=requestAnimationFrame(himmel)}});

/* ---------- Handbuch ---------- */
const kapitelZu=t=>HANDBUCH.find(k=>k.reiter===t)||HANDBUCH[0];
function handbuch(id){const k=HANDBUCH.find(x=>x.id===id),n=HANDBUCH.indexOf(k),w=HANDBUCH[n+1];
  blatt(`<div class="feudel"><div class="kopf">${bild(k.icon,64)}<div><small>Handbuch</small><h1>${esc(k.titel)}</h1></div></div><p class="zitat">${k.feudel.startsWith('„')?esc(k.feudel):`„${esc(k.feudel)}“`} <small>Opa Feudel</small></p></div><dl class="hb">${k.teile.map(([a,b])=>`<div><dt>${esc(a)}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl><div class="reihe"><button data-inhalt>Alle Kapitel</button>${w?`<button data-kap="${w.id}">Weiter: ${esc(w.titel)}</button>`:''}</div><button class="link" data-zu>Schließen</button>`)}
const hbListe=q=>{q=q.trim().toLocaleLowerCase('de');if(!q)return HANDBUCH.map(k=>`<button class="p" data-kap="${k.id}">${bild(k.icon,30)}<span><b>${esc(k.titel)}</b></span><i></i></button>`).join('');
  return HANDBUCH.flatMap(k=>k.teile.filter(([a,b])=>`${k.titel} ${a} ${b}`.toLocaleLowerCase('de').includes(q)).map(([a,b])=>`<button class="p" data-kap="${k.id}">${bild(k.icon,30)}<span><b>${esc(a)}</b><small>${esc(b)}</small></span><i></i></button>`)).join('')||'<p>Dazu steht hier nichts. Frag mal den Schwamm.</p>'};
function inhalt(){blatt(`<h1>Opa Feudels Handbuch</h1><p class="leise">Tipp ein Kapitel an oder such nach einem Wort.</p><input type="text" id="hbs" placeholder="Zum Beispiel Kopfgeld" aria-label="Handbuch durchsuchen" autocomplete="off"><div id="hbl" style="margin-top:12px">${hbListe('')}</div><button class="gross" data-zu>Schließen</button>`)}
document.addEventListener('input',e=>{if(e.target.id==='hbs')$('#hbl').innerHTML=hbListe(e.target.value)});
function glanzKlick(b,D,has){
  if(has('hilfebuch')){handbuch(kapitelZu(tab).id);return true}if(has('kap')){handbuch(D.kap);return true}if(has('inhalt')){inhalt();return true}
  if(has('bewegung')){localStorage.still=still()?'0':'1';wetter();zeichne();melde(still()?'Animationen aus. Alles steht still, sogar der Drache.':'Animationen an. Der Drache streckt sich.');return true}
  return false}
