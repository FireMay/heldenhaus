'use strict';
/* Opa Feudel erzählt. Dazu eigene Bosse, Streiche, Schatztruhe, Händler, geheime Abzeichen und das Jahrbuch. */
const drei=()=>S.w===3&&!!L?.geschichten;
const bossI=id=>{const b=S.own?.find(x=>x.id===id);return b?{...b,worte:L.worte_eigen}:aus('bosse',id)};
const ordenI=id=>aus('abzeichen',id)||aus('geheim',id);
const ordenFeier=r=>(r?.badges||[]).forEach(x=>feiere(abzeichenFest(x)));

/* ---------- Erzähler ---------- */
let geschichten=[],seite=0,prologGesehen=false;
const einsetzen=(t,s)=>esc(t).replaceAll('{b}',esc(s.b||''));
const erzaehlung=s=>{const g=L.geschichten[s.k];return g&&{titel:einsetzen(g.title,s),text:g.text.map(t=>`<p>${einsetzen(t,s)}</p>`).join('')}};
const brief=s=>s.k.startsWith('brief');
function vorlesen(){const s=geschichten[seite],g=erzaehlung(s),ende=seite===geschichten.length-1;
  blatt(`<div class="feudel ${brief(s)?'post':''}"><div class="kopf">${bild(brief(s)?'envelope':L.erzaehler.icon,64)}<div><small>${brief(s)?'Ein Brief liegt auf der Matte':esc(L.erzaehler.name)+' erzählt'}</small><h1>${g?.titel||''}</h1></div></div>${g?.text||''}</div><button class="gold gross" data-weiter>${ende?(brief(s)?'Zusammenknüllen':'Danke, Opa Feudel'):'Weiter'}</button>${ende?'':`<button class="link" data-genug>${geschichten.length>2?'Geschichte überspringen':'Später'}</button>`}`);
  $('#blatt>div').scrollTop=0}
function zuhoeren(f=()=>true){if(!drei())return;const l=S.story.filter(s=>s.neu&&f(s)&&L.geschichten[s.k]);if(!l.length)return;geschichten=l;seite=0;vorlesen()}
const gehoert=l=>tu('story_read',{ids:l.map(s=>s.id)}).then(ordenFeier).catch(()=>{});
function prolog(){if(prologGesehen||!drei()||!S.me||startet||!$('#blatt').hidden||!S.story.some(s=>s.neu&&s.k==='prolog1'))return;prologGesehen=true;zuhoeren(s=>s.k.startsWith('prolog'))}
const feudelRuft=()=>`<div class="fest"><div class="orden">${bild(L.erzaehler.icon,92)}</div><h1>Opa Feudel räuspert sich</h1><p>Er hat etwas gefunden. Und er platzt gleich.</p></div><button class="gold gross" data-hoer>Zuhören</button><button class="link" data-zu>Später</button>`;
/* Was gerade jemand von mir will: Geschichten, Briefe, Streiche */
function stimmen(){if(!drei())return'';const neu=S.story.filter(s=>s.neu&&L.geschichten[s.k]),br=neu.filter(brief),er=neu.filter(s=>!brief(s)),st=S.pranks.find(p=>p.to===S.me),x=st&&aus('streiche',st.prank);
  return (br.length?`<div class="karte ruf">${bild('envelope',42)}<div><h3>Post vom Boss</h3><p>${esc(br[0].b)} hat geschrieben. Das Papier ist zerknittert.</p></div><button class="gold" data-hoer="brief">Aufmachen</button></div>`:'')
  +(er.length?`<div class="karte ruf">${bild(L.erzaehler.icon,42)}<div><h3>Opa Feudel räuspert sich</h3><p>„${erzaehlung(er[0]).titel}“${er.length>1?er.length===2?' und noch eine':` und ${er.length-1} weitere`:''}. Setzt euch.</p></div><button class="gold" data-hoer>Zuhören</button></div>`:'')
  +(st?`<div class="karte ruf">${bild(x.icon,42)}<div><h3>${esc(held(st.from)?.name)} spielt dir einen Streich</h3><p><b>${esc(x.name)}:</b> ${esc(x.text)}</p></div><button class="gold" data-streichja="${st.id}">Gemacht, +${x.gold} Gold</button><button data-streichnein="${st.id}">Kneifen</button></div>`:'')}
const omen=()=>!drei()?[]:[...S.omens.map(o=>{const e=aus('ereignisse',o.id);return[e.icon,`<b>${esc(e.name)}:</b> ${esc(e.wirkung)}`]}),...(S.dealer?[[L.haendler.icon,`${esc(L.haendler.name)} ist da! Er steht mit seinem Karren im Laden.`]]:[])];
function buch(){const l=S.story.filter(s=>!s.neu&&L.geschichten[s.k]);
  blatt(`<h1>Opa Feudels Geschichten</h1><p class="leise">${esc(L.erzaehler.text)}</p>${l.length?[...l].reverse().map(s=>`<button class="p" data-nochmal="${s.id}">${bild(brief(s)?'envelope':L.erzaehler.icon,28)}<span><b>${erzaehlung(s).titel}</b>${s.ts?`<small>${datum(s.ts)}</small>`:'<small>Wie alles begann</small>'}</span><i></i></button>`).join(''):'<p>Noch hat er nichts erzählt. Oder du hast nicht zugehört.</p>'}<button class="gross" data-zu>Schließen</button>`)}
const buecher=()=>!drei()?'':`<div class="reihe" style="margin-bottom:12px"><button data-buch>${bild(L.erzaehler.icon,22)} Geschichten</button><button data-jahr="${S.years[0]||''}">${bild('book-cover',22)} Jahrbuch</button></div>`;

/* ---------- Eigene Bosse ---------- */
const FRATZEN=['ogre','minotaur','cyclops','goblin','octopus','beast-eye','rock-golem','troll','imp','gargoyle','slime','shambling-mound','paint-roller','brick-wall','ladder','bat','ghost','vampire-dracula','sea-serpent','spider-alt','carnivorous-plant','envelope'];
const eigeneBosse=()=>!drei()?'':`<h2>Eure eigenen Bosse</h2><p class="leise">Macht aus einem echten Großprojekt einen Gegner, mit Namen und Geschichte.</p>${S.own.length?`<div class="bosse">${S.own.map(b=>`<button data-geschichte="${b.id}">${bild(b.icon,58)}<b>${esc(b.name)}</b><small>${esc(b.wo)}</small>${b.won?`<u>${b.won}×</u>`:''}</button>`).join('')}</div>`:''}<button class="gross" data-bauen="">Eigenen Boss bauen</button>`;
function bauen(id){const b=S.own.find(x=>x.id===id)||{name:'',wo:'',intro:'',ende:'',icon:FRATZEN[0],schritte:[]};auswahl=b.icon;
  blatt(`<h1>${id?'Boss umbauen':'Einen Boss bauen'}</h1><form novalidate id="fboss" data-id="${id||''}"><label>Welches Projekt ist es?<input type="text" id="bwo" maxlength="60" placeholder="Flur renovieren" value="${esc(b.wo)}"></label><label>Wie heißt der Boss?<input type="text" id="bname" maxlength="40" placeholder="Der Tapetendämon" value="${esc(b.name)}"></label><label>Seine Schwachstellen, eine pro Zeile<textarea id="bteile" rows="6" placeholder="Tapete abkratzen&#10;Löcher spachteln&#10;Wände streichen">${esc(b.schritte.join('\n'))}</textarea></label><p class="leise" style="margin-top:6px">Drei bis zehn Teile. Jeder wird eine eigene Quest, und je mehr es sind, desto zäher ist er.</p><label>Seine Geschichte, wenn du magst<textarea id="bintro" rows="4" maxlength="600">${esc(b.intro)}</textarea></label><label>Was passiert, wenn er fällt?<textarea id="bende" rows="2" maxlength="300">${esc(b.ende)}</textarea></label><label>Seine Fratze<div class="bilder">${bilder([...new Set([b.icon,...FRATZEN])],b.icon)}</div></label><p class="fehler" id="tfehler" role="alert"></p><button class="gold gross">${id?'Speichern':'Zum Leben erwecken'}</button></form><div class="reihe" style="margin-top:10px"><button data-zu>Abbrechen</button>${id?`<button data-bossweg="${id}">Löschen</button>`:''}</div>`)}

/* ---------- Streiche ---------- */
function streichHand(){if(!drei()||!andere().length)return'';const h=ich(),l=Object.entries(h.pranks);
  return `<h2>Streichkarten</h2>${l.length?`<p class="leise">Harmlos, freiwillig und ein bisschen albern. Wer mitmacht, bekommt Gold.</p>${l.map(([i,n])=>{const x=aus('streiche',i);return `<button class="p" data-streich="${i}">${bild(x.icon,30)}<span><b>${esc(x.name)}${n>1?`, ${n}×`:''}</b><small>${esc(x.text)}</small></span><i></i></button>`}).join('')}`:'<p class="leise">Gerade keine auf der Hand. Montags gibt es eine neue, manchmal steckt auch eine in einer Quest.</p>'}`}
const streichFund=i=>{const x=aus('streiche',i);return `<div class="fest"><h2>Eine Streichkarte!</h2><div class="orden">${bild(x.icon,92)}</div><h1>${esc(x.name)}</h1><p>${esc(x.text)}</p><p class="leise">Du findest sie unter „Team“. Such dir ein Opfer aus.</p></div><button class="gold gross" data-zu>Leise kichern</button>`};

/* ---------- Truhe und Händler ---------- */
function truhe(){if(!drei())return'';const c=S.chest,h=ich();if(!c)return `<div class="karte ruf">${bild('locked-chest',42)}<div><h3>Gemeinsame Schatztruhe</h3><p>Spart zusammen auf etwas Großes, zum Beispiel einen Ausflug.</p></div><button data-truheneu>Truhe aufstellen</button></div>`;
  const voll=c.sum>=c.goal,fehlt=c.goal-c.sum;return `<div class="karte ${c.sum>=c.goal*.8?'rappelt':''}"><div class="ruf2">${bild(voll?'open-treasure-chest':'locked-chest',46)}<div><h3>${esc(c.name)}</h3><small>${c.sum} von ${c.goal} Gold. ${Object.entries(c.given).map(([r,n])=>`${esc(held(r)?.name)} ${n}`).join(', ')}</small></div></div>${leiste(c.sum,c.goal)}<div class="reihe">${voll?'<button class="gold" data-truheauf>Truhe öffnen!</button>':[10,25,50].map(n=>Math.min(n,fehlt)).filter((n,i,a)=>a.indexOf(n)===i).map(n=>`<button class="gold" data-hinein="${n}" ${h.gold<n?'disabled':''}>${n} hinein</button>`).join('')+'<button data-truheweg>Auflösen</button>'}</div></div>`}
function haendlerStand(){if(!drei()||!S.dealer)return'';const d=S.dealer,h=ich(),H=L.haendler;
  return `<div class="karte haendler"><div class="ruf2">${bild(H.icon,46)}<div><h3>${esc(H.name)}</h3><small>${esc(d.says)}</small></div></div>${d.wares.map((w,i)=>{const x=w.typ==='karte'?karte(w.id):w.typ==='streich'?aus('streiche',w.id):null,weg=d.bought.includes(i);return `<div class="q li">${bild(x?.icon||'crown',32)}<div><b>${esc(x?.name||w.id)}</b><small>${w.typ==='karte'?`${x.rang[0].toUpperCase()+x.rang.slice(1)}: ${wirkung(x)}`:w.typ==='streich'?'Streichkarte':'Ein Titel. Nutzlos, aber glänzend.'}</small></div>${weg?'<small style="text-align:center">Gekauft</small>':`<button class="gold" data-krämer="${i}" data-preis="${w.price}" ${h.gold<w.price?'data-arm':''}>${w.price}<span>Gold</span></button>`}</div>`}).join('')}<small>Montag ist er wieder weg.</small></div>`.replaceAll('data-krämer','data-kraemer')}

/* ---------- Geheime Abzeichen ---------- */
const geheimeOrden=h=>!drei()?'':`<h2>Geheime Abzeichen</h2><div class="orden2">${L.geheim.map(a=>{const da=h.badges.includes(a.id);return `<button data-geheim="${a.id}" class="${da?'an':''}" aria-label="${da?esc(a.name):'Noch geheim'}">${da?bild(a.icon,34):'<b class="frage">?</b>'}</button>`}).join('')}</div>`;

/* ---------- Jahrbuch ---------- */
const zahl=(n,e,m)=>`${n===1?(e==='Quest'||e==='Karte'?'Eine':'ein'):n} ${n===1?e:m}`;
function jahrbuch(j){frage({type:'heldenhaus/jahrbuch',jahr:j}).then(b=>{const n=b.heroes.reduce((a,h)=>a+h.quests,0);
  blatt(`<h1>Jahrbuch ${esc(b.year)}</h1>${S.years.length>1?`<div class="filter">${S.years.map(y=>`<button data-jahr="${y}" aria-pressed="${y===j}">${y}</button>`).join('')}</div>`:''}<p>${zahl(n,'Quest','Quests')}, ${zahl(b.wins.length,'besiegter Boss','besiegte Bosse')}, ${b.chapters.length} Kapitel Heldensage.</p><p class="leise">Daraus wird ein kleines Buch mit euren Helden, allen Siegen, der Heldensage und Opa Feudels Geschichten. Du kannst es als PDF sichern oder drucken. Am schönsten ist es natürlich am Jahresende.</p><button class="gold gross" data-druck="${j}">Buch öffnen und drucken</button><button class="link" data-zu>Schließen</button>`);jahr=b}).catch(e=>melde(e.message))}
let jahr=null;
function buchseiten(b){const n=b.heroes.reduce((a,h)=>a+h.quests,0),k=(i,z)=>bild(i,z),geschichten=b.story.map(s=>({s,g:erzaehlung(s)})).filter(x=>x.g&&!brief(x.s)),post=b.story.filter(brief).map(s=>erzaehlung(s)).filter(Boolean);
  return `<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Heldenhaus Jahrbuch ${esc(b.year)}</title><style>
@font-face{font-family:Cinzel;font-weight:700;src:url(fonts/cinzel-latin-700.woff2)}@font-face{font-family:Spectral;font-weight:400;src:url(fonts/spectral-latin-400.woff2)}@font-face{font-family:Spectral;font-weight:600;src:url(fonts/spectral-latin-600.woff2)}
@page{size:A5;margin:16mm 15mm}*{box-sizing:border-box}body{margin:0;color:#2b1a10;font:11.5pt/1.5 Spectral,Georgia,serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}h1,h2,h3{font-family:Cinzel,Georgia,serif;line-height:1.2;color:#7a2a10;break-after:avoid}h1{font-size:22pt;margin:0 0 5mm;break-before:page}h2{font-size:14pt;margin:0 0 2mm}p{margin:0 0 3mm;orphans:3;widows:3}small{color:#7d6348}
.titel{height:170mm;display:grid;place-items:center;align-content:center;text-align:center}.titel svg{color:#a8401a}.titel h1{break-before:auto;font-size:34pt;margin:6mm 0 2mm}.titel b{font:700 46pt/1 Cinzel,serif;color:#b8862f}.titel p{font-size:13pt;margin-top:6mm}
.held{display:grid;grid-template-columns:22mm 1fr;gap:5mm;align-items:center;padding:4mm 0;border-bottom:.3mm solid #d9c39c;break-inside:avoid}.held svg{color:#7a2a10}.sieg{display:grid;grid-template-columns:16mm 1fr;gap:5mm;margin-bottom:5mm;break-inside:avoid}.sieg svg{color:#a8401a}.orden{display:flex;flex-wrap:wrap;gap:3mm;margin-top:2mm}.orden svg{color:#b8862f}
.kap{margin-bottom:9mm}.kap p:first-of-type::first-letter{font:700 26pt/1 Cinzel,serif;color:#a8401a}table{border-collapse:collapse;width:100%;margin:3mm 0}td{padding:1.5mm 0;border-bottom:.2mm solid #d9c39c}td:last-child{text-align:right;font-weight:600}.schluss{text-align:center;padding-top:50mm}</style></head><body>
<section class="titel">${k('spiked-dragon-head',190)}<h1>Heldenhaus</h1><b>${esc(b.year)}</b><p>Die wahre und kaum übertriebene Geschichte<br>von ${b.heroes.map(h=>esc(h.name)).join(' und ')}</p></section>
<h1>Die Helden</h1>${b.heroes.map(h=>`<div class="held">${k(h.icon,72)}<div><h2>${esc(h.name)}</h2>${zahl(h.quests,'Quest','Quests')} in diesem Jahr, ${zahl(h.cards,'Karte','Karten')} im Album<div class="orden">${h.badges.map(x=>ordenI(x)).filter(Boolean).map(a=>k(a.icon,24)).join('')}</div></div></div>`).join('')}
<p style="margin-top:6mm">Zusammen waren es <b>${zahl(n,'Quest','Quests')}</b>${b.together?`, ${b.together} davon Seite an Seite`:''}.</p>${b.areas.length?`<h2>Wo am meisten gekämpft wurde</h2><table>${b.areas.map(([a,c])=>`<tr><td>${esc(a)}</td><td>${c}</td></tr>`).join('')}</table>`:''}${b.chests.length?`<p>Gemeinsam erspart: ${b.chests.map(esc).join(', ')}.</p>`:''}
${b.wins.length?`<h1>Die Besiegten</h1>${b.wins.map(w=>`<div class="sieg">${k(w.icon,54)}<div><h2>${esc(w.name)}</h2><small>Gefallen am ${datum(w.date)}</small><p>${esc(w.end)}</p></div></div>`).join('')}`:''}
${b.chapters.length?`<h1>Die Heldensage</h1>${b.chapters.map(c=>`<div class="kap"><small>Kapitel ${c.nr}, Woche ab ${datum(c.start)}</small><h2>${esc(c.title)}</h2>${c.text.map(t=>`<p>${esc(t)}</p>`).join('')}</div>`).join('')}`:''}
${geschichten.length?`<h1>Opa Feudel erzählt</h1>${geschichten.map(({g})=>`<div class="kap"><h2>${g.titel}</h2>${g.text}</div>`).join('')}`:''}
${post.length?`<h1>Gesammelte Drohbriefe</h1>${post.map(g=>`<div class="kap"><h2>${g.titel}</h2>${g.text}</div>`).join('')}`:''}
<h1 class="schluss">Und nächstes Jahr<br>alles noch mal.</h1></body></html>`}

/* ---------- Eingaben ---------- */
async function feudelKlick(b,D,has){const gut=(p,t,f)=>p.then(r=>{if(t)melde(typeof t==='function'?t(r):t);ordenFeier(r);f?.(r)}).catch(()=>{});
  if(has('weiter')){N.brumm();if(++seite<geschichten.length)vorlesen();else{const l=geschichten.filter(s=>s.neu);geschichten=[];zu();if(l.length)gehoert(l)}return true}
  if(has('genug')){const l=geschichten.filter((s,i)=>s.neu&&(i<seite||s.k.startsWith('prolog')));geschichten=[];zu();if(l.length)gehoert(l);melde('Alles nachzulesen in der Chronik, unter „Geschichten“.');return true}
  if(has('hoer')){const br=D.hoer==='brief';if(!$('#blatt').hidden){$('#blatt').hidden=true;$('#blatt').innerHTML=''}zuhoeren(s=>brief(s)===br);if($('#blatt').hidden)zu();return true}
  if(has('buch')){buch();return true}
  if(has('nochmal')){geschichten=[S.story.find(s=>s.id===D.nochmal)];seite=0;vorlesen();return true}
  if(has('streich')){const x=aus('streiche',D.streich);blatt(`<div class="fest"><div class="orden">${bild(x.icon,92)}</div><h1>${esc(x.name)}</h1><p>${esc(x.text)}</p><p class="leise">Wer mitmacht, bekommt ${x.gold} Gold, du 5. Kneifen kostet nichts.</p></div><div class="knoepfe">${andere().map(h=>`<button class="gold gross" data-opfer="${h.ref}" data-karte2="${x.id}">${esc(h.name)} reinlegen</button>`).join('')}<button class="link" data-zu>Noch aufheben</button></div>`);return true}
  if(has('opfer')){zu();gut(tu('prank',{prank:D.karte2,with:D.opfer}),`Streich ist unterwegs. Guck unschuldig.`);return true}
  if(has('streichja')){gut(tu('prank_yes',{id:D.streichja}),r=>`Großartig! +${r.gold} Gold für die Kunst.`);return true}
  if(has('streichnein')){gut(tu('prank_no',{id:D.streichnein}),'Gekniffen. Kein Problem, das bleibt unter uns.');return true}
  if(has('truheneu')){blatt(`<h1>Worauf spart ihr?</h1><form novalidate id="ftruhe"><label>Euer Ziel<input type="text" id="cname" maxlength="60" list="cvor" placeholder="${esc(L.truhe[0])}"><datalist id="cvor">${L.truhe.map(x=>`<option value="${esc(x)}">`).join('')}</datalist></label><label>Wie viel Gold?<input type="number" id="cziel" min="50" max="10000" inputmode="numeric" value="400"></label><p class="leise" style="margin-top:6px">Zu zweit schafft ihr ungefähr 60 bis 80 Gold am Tag.</p><p class="fehler" id="tfehler" role="alert"></p><button class="gold gross">Truhe aufstellen</button></form><button class="link" data-zu>Abbrechen</button>`);return true}
  if(has('hinein')){gut(tu('chest_give',{gold:+D.hinein}),r=>`${r.gold} Gold klimpern in die Truhe.`);return true}
  if(has('truheauf')){const n=S.chest.name;gut(tu('chest_open'),null,()=>feiere(`<div class="fest"><h2>Klick. Quietsch. Glitzer!</h2><div class="orden ruettelt" data-fx="truhe">${bild('open-treasure-chest',92)}</div><h1>${esc(n)}</h1><p>Gemeinsam gespart, gemeinsam verdient. Der Gutschein liegt bei jedem von euch im Laden.</p></div><button class="gold gross" data-zu>Jubeln</button>`));return true}
  if(has('truheweg')){if(sicher(b,'Alle bekommen ihr Gold zurück. Auflösen?'))gut(tu('chest_stop'),'Truhe aufgelöst, Gold zurück.');return true}
  if(has('kraemer')){if(has('arm')){melde(`Dir fehlen ${D.preis-ich().gold} Gold. Er hält die Hand trotzdem auf.`);return true}if(!has('sicher')){b.dataset.sicher=1;b.innerHTML='Kaufen?';return true}
    gut(tu('dealer_buy',{item:+D.kraemer,week:S.dealer.week}),r=>r.typ==='titel'?`Du bist jetzt ${r.id}. Er verbeugt sich, sehr tief.`:'Gekauft! „Beehren Sie mich wieder“, ruft er. „Oder auch nicht.“',r=>{if(r.typ==='karte')feiere(beuteFest(r.id))});return true}
  if(has('geheim')){const a=aus('geheim',D.geheim),da=ich().badges.includes(a.id);blatt(`<div class="fest"><div class="orden ${da?'':'matt'}">${da?bild(a.icon,92):'<b class="frage gross2">?</b>'}</div><h1>${da?esc(a.name):'Noch geheim'}</h1><p>${esc(da?a.text:a.hinweis)}</p></div><button class="gross" data-zu>Schließen</button>`);return true}
  if(has('bauen')){bauen(D.bauen);return true}
  if(has('bossweg')){if(sicher(b,'Wirklich löschen?')){zu();gut(tu('boss_delete',{boss:D.bossweg}),'Gelöscht. Kampflos. Er ist ein bisschen gekränkt.')}return true}
  if(has('jahr')){if(D.jahr)jahrbuch(D.jahr);else melde('Fürs Jahrbuch braucht es erst eine erledigte Quest.');return true}
  if(has('druck')){if(!N.drucke){melde('Drucken geht nur in der App.');return true}N.drucke(buchseiten(jahr),`Heldenhaus Jahrbuch ${D.druck}`);return true}
  return false}
async function feudelFormular(f,e){
  const sende=async(op,x)=>frage({type:'heldenhaus/op',data:{op,op_id:kennung(),...x}});
  if(f==='fboss'){const id=e.dataset.id,data={name:$('#bname').value,wo:$('#bwo').value,intro:$('#bintro').value,ende:$('#bende').value,icon:auswahl,schritte:$('#bteile').value.split('\n').map(x=>x.trim()).filter(Boolean)};
    const r=await sende(id?'boss_edit':'boss_add',{...(id&&{boss:id}),data});zu();melde(id?'Umgebaut. Er hat jetzt eine neue Frisur.':'Er lebt! Und er guckt schon böse.');if(!id)setTimeout(()=>S.own.some(x=>x.id===r.boss)&&geschichte(r.boss),500);return true}
  if(f==='ftruhe'){await sende('chest_set',{name:$('#cname').value||L.truhe[0],goal:parseInt($('#cziel').value,10)||0});zu();melde('Die Truhe steht. Jetzt muss nur noch was rein.');return true}
  return false}
