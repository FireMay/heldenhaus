'use strict';
/* Bauplätze, Teelöffel und der Schmutz, den gelangweilte Bosse hinterlassen. */
const bauI=id=>aus('bauten',id);
const kannBauen=()=>!!S?.bau&&!!L?.bauten;
const sterne=n=>'★'.repeat(n)+`<i>${'★'.repeat(3-n)}</i>`;
const nutzen=(b,i)=>['Quests von hier bringen noch 1 Gold mehr.','Dazu 5 % mehr Punkte.',b.wirkung][i];
function kasse(id=''){const h=ich(),g=S.bau.fund;
  return `<div class="karte bk"><div class="ruf2">${bild('coins-pile',40)}<div><h3>Baukasse: ${g} Gold</h3><small>Was hier liegt, gehört allen und wird nur verbaut. Du hast ${h.gold} Gold.</small></div></div><div class="reihe">${[10,50,h.gold].filter((n,i,a)=>n>0&&a.indexOf(n)===i).map(n=>`<button data-einzahlen="${n}" data-land2="${id}" ${h.gold<n?'disabled':''}>${n===h.gold?`Alles, ${n}`:n} einzahlen</button>`).join('')||'<small>Dein Beutel ist leer. Eine Quest hilft.</small>'}</div></div>`}
/* Steht im Fenster eines befreiten Landes */
function bauplatz(id){if(!kannBauen()||!bauI(id)||!S.bosses.find(x=>x.id===id)?.won)return'';const b=bauI(id),n=S.bau.builds[id]||0,p=S.bau.prices[n],fehlt=p-S.bau.fund;
  return `<h2>Bauplatz: ${esc(b.name)}</h2><div class="karte"><div class="ruf2">${bild(b.icon,56)}<div><b class="st3" aria-label="Stufe ${n} von 3">${sterne(n)}</b><small style="display:block">${n?esc(b.stufen[n-1]):'Hier steht noch nichts. Aber der Boden ist frisch gewischt.'}</small></div></div>
  <ul class="hiebe">${[0,1,2].map(i=>`<li class="${i<n?'da':''}"><span>${nutzen(b,i)}</span><span>${i<n?'Gebaut':S.bau.prices[i]+' Gold'}</span></li>`).join('')}</ul>
  ${n<3?`<button class="gold gross" data-baue="${id}" ${fehlt>0?'disabled':''}>${fehlt>0?`Es fehlen noch ${fehlt} Gold`:n?`Auf Stufe ${n+1} ausbauen, ${p} Gold`:`Bauen, ${p} Gold`}</button>`:b.knopf?`<button class="gold gross" data-besonders="${id}" ${S.bau.ready.includes(id)?'':'disabled'}>${S.bau.ready.includes(id)?esc(b.knopf):'Am Montag wieder'}</button>`:''}</div>${n<3?kasse(id):''}`}
const baukasse=()=>kannBauen()&&befreit()?`<div class="hin">${bild('coins-pile',26)}<span>In der Baukasse ${S.bau.fund===1?'liegt':'liegen'} <b>${S.bau.fund} Gold</b>. Tipp ein befreites Land an, um dort zu bauen.</span></div>`:'';
const richtfest=(id,n)=>{const b=bauI(id);return `<div class="fest"><h2>${n>1?'Ausgebaut!':'Richtfest!'}</h2>${landkarte(id)}<h1 data-fx="stempel">${esc(b.name)} <span class="st3">${sterne(n)}</span></h1><p>${esc(b.stufen[n-1])}</p><p class="leise">${esc(nutzen(b,n-1))}</p></div><button class="gold gross" data-zu>Band durchschneiden</button>`};
function boerse(){const h=ich(),l=L.karten.filter(c=>h.cards[c.id]>1);
  blatt(`<h1>Sockenbörse</h1><p class="leise">${l.length?'Welche doppelte Karte gibst du her? Du bekommst eine zufällige andere vom selben Rang.':'Du hast gerade keine doppelte Karte. Der Makler zuckt mit den Schultern.'}</p><div class="album">${l.map(c=>`<button data-eintausch="${c.id}">${kartenbild(c,54,h.cards[c.id])}</button>`).join('')}</div><button class="link" data-zu>Schließen</button>`)}
function aufschub(){const l=sichtbar().filter(t=>t.open&&!t.waiting);
  blatt(`<h1>Orangerie</h1><p class="leise">${l.length?'Welche Quest darf bis morgen in der Sonne liegen?':'Heute ist nichts mehr offen. Setz dich trotzdem kurz auf die Bank.'}</p>${l.map(t=>`<button class="p" data-spaeter="${t.id}">${bild(t.icon,30)}<span><b>${esc(t.name)}</b></span><i></i></button>`).join('')}<button class="link" data-zu>Schließen</button>`)}
/* Hinweise über den Quests */
function bauHinweise(){if(!kannBauen())return[];const z=[],s=S.bau.spoon,l=s.land&&landI(s.land);
  if(l)z.push(['spoon',`<b>Da glänzt etwas!</b> Auf der Karte liegt ein verirrter Teelöffel (${esc(l.name)}). Die nächste Quest im Bereich ${esc(l.bereich)} hebt ihn auf. ${s.n} von ${s.all} habt ihr schon.`]);
  if(S.bau.forecast!=null)z.push(['observatory',S.bau.forecast?'Die Sternwarte meldet: Am Wochenende kommt der Händler.':'Die Sternwarte meldet: Dieses Wochenende kommt kein Händler.']);
  return z}
const loeffelFest=n=>`<div class="fest"><h2>Teelöffel gefunden!</h2><div class="orden" data-fx="stempel">${bild('spoon',92)}</div><h1>${n} von ${S.bau.spoon.all}</h1><p>${n===S.bau.spoon.all?'Die Schublade ist komplett! Ihr alle dürft ab heute den Titel „Silberne Spürnase“ tragen.':eins(['Er tut so, als wäre er nie weg gewesen.','An ihm klebt noch Joghurt. Kirsche.','Er war nur kurz draußen, sagt er. Seit 2019.','Er blinzelt ins Licht und fragt nach dem Zucker.','Er hat Sand am Stiel und will nicht darüber reden.'])}</p><p class="leise">Finderlohn: 5 Gold, schon eingerechnet.</p></div><button class="gold gross" data-zu>In die Schublade</button>`;
function bauKlick(b,D,has){const gut=(p,t,f)=>p.then(r=>{if(t)melde(typeof t==='function'?t(r):t);ordenFeier(r);f?.(r)}).catch(()=>{});
  if(has('einzahlen')){b.disabled=true;gut(tu('fund_give',{gold:+D.einzahlen}),r=>`${r.gold} Gold klimpern in die Baukasse.`,()=>setTimeout(()=>{if(!$('#blatt').hidden&&$('#blatt .bk')&&D.land2)geschichte(D.land2)},250));return true}
  if(has('baue')){b.disabled=true;gut(tu('build',{land:D.baue}),null,r=>setTimeout(()=>{zu();feiere(richtfest(r.land,r.level))},250));return true}
  if(has('besonders')){const art=bauI(D.besonders).art;if(art==='tausch'){boerse();return true}if(art==='aufschub'){aufschub();return true}b.disabled=true;gut(tu('special',{land:D.besonders}),r=>r.said,()=>zu());return true}
  if(has('eintausch')){const land=L.bauten.find(x=>x.art==='tausch').id;gut(tu('special',{land,card:D.eintausch}),null,r=>{zu();feiere(beuteFest(r.card))});return true}
  if(has('spaeter')){const land=L.bauten.find(x=>x.art==='aufschub').id;gut(tu('special',{land,task:D.spaeter}),r=>r.said,()=>zu());return true}
  if(has('raeume')){hausFrage(false);return true}
  if(has('sauber')){geputzt();return true}
  return false}

/* ---------- Schmutz: liegt über den Quests, bis er weggewischt ist ---------- */
let dreck=null;
const pfade=n=>[...(SYMBOLE[n]||'').matchAll(/ d="([^"]+)"/g)].map(m=>new Path2D(m[1]));
function schmutz(){const a=S?.bau?.attack,soll=a&&L?.angriffe&&!startet&&tab==='Quests'&&S.me&&!ich().rest&&!S.team_rest&&$('#blatt').hidden&&localStorage.geputzt!==a.id;
  if(!soll){dreck?.el.remove();dreck=null;return}if(dreck?.id===a.id)return;dreck?.el.remove();
  const name=bossI(a.boss)?.name||'Der Boss',t=L.angriffe.find(x=>x.id===a.boss)||L.angriffe.find(x=>x.id==='eigen'),r=$('#sicht').getBoundingClientRect(),el=document.createElement('div');
  el.id='dreck';el.style.cssText=`left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px`;
  el.innerHTML=`<canvas aria-hidden="true"></canvas><div class="dt" role="alert"><h2>${esc(t.titel.replaceAll('{b}',name))}</h2><p>${esc(t.text)}</p><p><b>Wisch es mit dem Finger weg!</b></p></div><button data-sauber>Heute nicht, einfach wegzaubern</button>`;
  document.body.append(el);const c=el.firstChild,d=Math.min(2,devicePixelRatio||1),k=c.getContext('2d'),B=r.width,H=r.height;c.width=B*d;c.height=H*d;k.scale(d,d);
  /* Grundschicht mit Flecken, darauf die Hinterlassenschaften des Bosses */
  k.fillStyle=t.farbe;k.fillRect(0,0,B,H);for(let i=0;i<150;i++){k.fillStyle=`rgba(${i%2?'0,0,0':'255,255,255'},${zz(.02,.08)})`;k.beginPath();k.ellipse(Math.random()*B,Math.random()*H,zz(12,80),zz(10,50),Math.random()*3,0,6.3);k.fill()}
  const p=t.icons.flatMap(n=>[pfade(n)]);for(let i=0;i<B*H/5200;i++){const z=zz(26,64)/512;k.save();k.translate(Math.random()*B,Math.random()*H);k.rotate(Math.random()*6.3);k.scale(z,z);k.translate(-256,-256);k.fillStyle=`rgba(${i%3?'20,10,5':'255,240,210'},${zz(.18,.42)})`;for(const q of p[i%p.length])k.fill(q);k.restore()}
  const nx=12,ny=Math.max(8,Math.round(H/B*12)),weg=new Set(),stand={id:a.id,el,fertig:t.fertig.replaceAll('{b}',name),B,H};dreck=stand;let vor=null;
  const wisch=e=>{const x=e.clientX-r.left,y=e.clientY-r.top;k.globalCompositeOperation='destination-out';k.lineCap='round';k.lineWidth=74;k.strokeStyle='#000';k.beginPath();k.moveTo(...(vor||[x,y]));k.lineTo(x+.1,y);k.stroke();
    const [ax,ay]=vor||[x,y],n=Math.max(1,Math.ceil(Math.hypot(x-ax,y-ay)/20));for(let i=0;i<=n;i++){const px=ax+(x-ax)*i/n,py=ay+(y-ay)*i/n;for(let u=0;u<nx;u++)for(let v=0;v<ny;v++)if(Math.hypot((u+.5)*B/nx-px,(v+.5)*H/ny-py)<38)weg.add(u*99+v)}
    vor=[x,y];el.classList.add('los');if(weg.size>nx*ny*.6)geputzt()};
  c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);vor=null;wisch(e)};c.onpointermove=e=>{if(e.buttons||e.pressure)wisch(e)};c.onpointerup=()=>vor=null}
function geputzt(){if(!dreck||dreck.weg)return;const d=dreck;d.weg=true;localStorage.geputzt=d.id;N.brumm();const r=d.el.getBoundingClientRect();wolke(r.left+r.width/2,r.top+r.height/2,{n:70,kraft:10,breit:120});d.el.classList.add('fort');melde(d.fertig);setTimeout(()=>{d.el.remove();if(dreck===d)dreck=null},still()?0:420)}
addEventListener('resize',()=>{dreck?.el.remove();dreck=null;schmutz()});
new MutationObserver(()=>schmutz()).observe(document.querySelector('#blatt'),{attributes:true,attributeFilter:['hidden']});

/* ---------- Wie sieht euer Haus aus? ---------- */
let gefragt=false;
const vorschauHaus=()=>{const b=$('#hausbild');if(b)b.innerHTML=KARTE&&L?landkarte():''};
function hausFrage(erster){const l=L?.zimmer;if(!l){if(erster)paket(true);else melde('Dafür braucht Home Assistant erst das neueste Heldenhaus.');return}
  const da=S.rooms||[],neu=S.rooms?l.filter(z=>S.rooms_new?.includes(z.id)).map(z=>`„${esc(z.name)}“`):[];const h=`<h1>Wie sieht euer Haus aus?</h1><p class="leise">Tipp an, was ihr habt. ${neu.length?`Neu zur Auswahl: ${neu.join(' und ')}.`:'Küche, Bad, Flur, Wohnzimmer und Schlafzimmer sind immer dabei.'} Ändern könnt ihr es später unter „Held“.</p><form novalidate id="fhaus"><div class="raumwahl">${l.map(z=>`<label class="wahl"><input type="checkbox" value="${z.id}" ${da.includes(z.id)?'checked':''}>${bild(z.icon,28)}<span>${esc(z.name)}</span></label>`).join('')}</div><div id="hausbild" class="kt" aria-hidden="true"></div><p class="fehler" id="tfehler" role="alert"></p><button class="gold gross">${erster?'So sieht es aus':'Speichern'}</button></form>${erster?'':'<button class="link" data-zu>Abbrechen</button>'}`;
  if(erster){$('#kopf').innerHTML=$('#reiter').innerHTML='';$('#sicht').innerHTML=h;$('#sicht').scrollTop=0}else blatt(h);plan=[...da];vorschauHaus()}
document.addEventListener('change',e=>{if(e.target.closest('#fhaus')){plan=[...document.querySelectorAll('#fhaus input:checked')].map(x=>x.value);vorschauHaus()}});
/* Wer schon spielt, wird nach dem Update genau einmal gefragt */
function hausNachfrage(){if(gefragt||S.rooms!==null&&!S.rooms_new?.length||!S.me||startet||!L?.zimmer||!$("#blatt").hidden)return;gefragt=true;hausFrage(false)}
