'use strict';
/* Helden, Laden, Beute, Bosse, Missionen, Heldensage und Aufkleber. Texte kommen als Lexikon aus Home Assistant. */
let L=(()=>{try{return JSON.parse(localStorage.lex)}catch{return null}})();
const aus=(t,id)=>L?.[t]?.find(x=>x.id===id);
const karte=id=>aus('karten',id);
const datum=d=>new Date(d.slice(0,10)+'T12:00').toLocaleDateString('de-DE',{day:'numeric',month:'long'});
let lexDa=false;
function holeLexikon(){if(S?.v!==2||lexDa)return;lexDa=true;frage({type:'heldenhaus/lexikon'}).then(l=>{L=l;merk('lex',l);zeichne();prolog()}).catch(()=>{lexDa=false})}
const alt=()=>S.v===2?'':'<div class="karte"><h3>Home Assistant hinkt hinterher</h3><p>Die App ist neuer als der Teil in Home Assistant. Aktualisiere dort Heldenhaus im Marketplace und starte einmal neu.</p></div>';
const tauschFuerMich=()=>S.trades?.filter(t=>t.to===S.me).length||0;
const freigabeFuerMich=()=>S.rewards?.filter(r=>r.beide&&!r.ok).length||0;
const andere=()=>S.heroes.filter(h=>h.ref!==S.me);
const werte=(a,b,c)=>`<div class="zahlen"><div>${a}</div><div>${b}</div><div>${c}</div></div>`;

/* ---------- Karten ---------- */
const wirkung=c=>{const w=c.bereich==='*'?'':` im Bereich ${c.bereich}`;return{gold:`${c.wert} Gold extra${w}`,xp:`${c.wert} % mehr Punkte${w}`,boss:`${c.wert} Schaden extra gegen Bosse`,beute:`${c.wert} % öfter Beute`,tag_xp:'Einen Tag doppelte Punkte für alle',tag_gold:'Einen Tag doppeltes Gold für alle',bosshieb:`${c.wert} Schaden auf einen Schlag`,kraefte:'Alle deine Kräfte sind sofort wieder bereit',karten:'Eine Karte für jeden Helden',frei:`Schiebt ${c.wert} offene Quests auf morgen`}[c.art]};
const RANG={'gewöhnlich':'g','selten':'s','legendär':'l'};
const kartenbild=(c,z=96,n=0)=>`<div class="ka ${RANG[c.rang]}"><div class="ar">${bild(c.icon,z)}${n>1?`<u>${n}×</u>`:''}</div><b>${esc(c.name)}</b></div>`;
const beuteFest=id=>{const c=karte(id);return c?`<div class="fest"><h2>Beute!</h2><button class="wende" data-wende aria-label="Karte umdrehen"><span class="hinten">${bild('card-pick',84)}<small>Antippen</small></span><span class="vorn">${kartenbild(c,120)}</span></button><p class="nachher"><b>${c.rang[0].toUpperCase()+c.rang.slice(1)}:</b> ${wirkung(c)}<br><em>${esc(c.text)}</em></p></div><button class="gold gross" data-zu>Einstecken</button>`:'<p>Du hast eine Karte gefunden.</p><button class="gold gross" data-zu>Einstecken</button>'};
const abzeichenFest=id=>{const a=ordenI(id);return `<div class="fest"><h2>Neues Abzeichen</h2><div class="orden">${bild(a?.icon,92)}</div><h1>${esc(a?.name)}</h1><p class="leise">${esc(a?.text)}</p></div><button class="gold gross" data-zu>Mit Stolz annehmen</button>`};
function album(){const h=ich(),da=Object.keys(h.cards).length;
  blatt(`<h1>Album</h1><p class="leise">${da} von ${L.karten.length} Karten. Nach fünf Quests ohne Fund kommt sicher eine.</p>${h.level<5?'<p class="leise">Anlegen geht ab Stufe 5. Sammeln, verkaufen und tauschen geht sofort.</p>':''}${['legendär','selten','gewöhnlich'].map(r=>`<h2>${r[0].toUpperCase()+r.slice(1)}</h2><div class="album">${L.karten.filter(c=>c.rang===r).map(c=>h.cards[c.id]?`<button data-karte="${c.id}" class="${h.equipped.includes(c.id)?'an':''}">${kartenbild(c,54,h.cards[c.id])}</button>`:`<div class="leer">${bild('padlock',28)}<small>${c.saison?esc(aus('saison',c.saison).name):'Fehlt noch'}</small></div>`).join('')}</div>`).join('')}<button class="gross" data-zu>Zuklappen</button>`)}
function karteZeigen(id){const c=karte(id),h=ich(),n=h.cards[id]||0,an=h.equipped.includes(id),ruht=h.played[id]&&h.played[id]>S.today;
  blatt(`<div class="fest einzeln">${kartenbild(c,120,n)}<p><b>${c.rang[0].toUpperCase()+c.rang.slice(1)}:</b> ${wirkung(c)}<br><em>${esc(c.text)}</em></p></div><div class="knoepfe">
  ${c.rang==='legendär'?`<button class="gold" data-spiel="${id}" ${ruht?'disabled':''}>${ruht?`Ruht bis ${datum(h.played[id])}`:'Ausspielen'}</button>`:`<button class="gold" data-anlegen="${id}" data-an="${an?'':1}" ${h.level<5?'disabled':''}>${h.level<5?'Anlegen ab Stufe 5':an?'Ablegen':'Anlegen'}</button>`}
  ${n>1?`<button data-verkauf="${id}">Eine verkaufen, +${{g:5,s:15,l:50}[RANG[c.rang]]} Gold</button>${andere().map(x=>`<button data-tausch="${id}" data-mit="${x.ref}">Mit ${esc(x.name)} tauschen</button>`).join('')}`:'<p class="leise">Tauschen und verkaufen geht, sobald du sie doppelt hast.</p>'}<button class="link" data-album>Zurück zum Album</button></div>`)}
function tauschen(id,mit){const x=held(mit),l=L.karten.filter(c=>x.cards[c.id]);
  blatt(`<h1>Was willst du dafür?</h1><p class="leise">Du gibst „${esc(karte(id).name)}“. ${esc(x.name)} muss zustimmen.</p><div class="knoepfe"><button class="gold" data-biete="${id}" data-mit="${mit}">Nichts, ich verschenke sie</button></div><div class="album" style="margin-top:14px">${l.map(c=>`<button data-biete="${id}" data-mit="${mit}" data-will="${c.id}">${kartenbild(c,54,x.cards[c.id])}</button>`).join('')||`<p class="leise">${esc(x.name)} hat noch keine Karten.</p>`}</div><button class="link" data-zu>Abbrechen</button>`)}

/* ---------- Quests ---------- */
const uhr=ende=>{const s=Math.max(0,Math.round((new Date(ende)-Date.now())/1000));return `${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`};
setInterval(()=>document.querySelectorAll('[data-ende]').forEach(x=>x.textContent=uhr(x.dataset.ende)),1000);
function questKopf(ruhe,heute,offen){
  const b=S.boss&&bossI(S.boss.id);if(b)bossBild=b.icon;
  if(ruhe||!b)return `<div class="drache schlaeft">${drache()}${ruhe?'':'<i>Z</i><i>Z</i><i>Z</i>'}</div><div class="boss"><h1>${ruhe?'Schonzeit':'Der Staubdrache schnarcht'}</h1>${ruhe?'':leiste(heute,heute+offen)}<small>${ruhe?'Der Drache macht auch Pause. Ehrenwort.':`Heute ${heute} von ${heute+offen} geschafft. Noch schläft er.`}</small>${!ruhe&&S.v===2?'<br><button class="link" data-tab="Team">Einen Boss herausfordern</button>':''}</div>${ruhe?'':hinweise()}`;
  return `<button class="bosskopf ${S.boss.hp<=S.boss.max/4?'wackelt':''}" data-tab="Team" aria-label="${esc(b.name)} ansehen"><span class="drache">${b.id==='staubdrache'?drache():gross(b.icon)}</span><h1>${esc(b.name)}</h1>${leiste(S.boss.hp,S.boss.max,'rot')}<small>${S.boss.hp} von ${S.boss.max} Lebenspunkten. ${esc(b.worte[S.boss.stage])}</small></button>${hinweise()}`}
const gross=(n,z=190)=>`<svg aria-hidden="true" width="${z}" height="${z}" viewBox="0 0 512 512"><defs><linearGradient id="bg1" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#ffd08a"/><stop offset=".35" stop-color="#e0591f"/><stop offset="1" stop-color="#4a160a"/></linearGradient></defs>${(SYMBOLE[n]||'').replaceAll('currentColor','url(#bg1)')}</svg>`;
function hinweise(){if(S.v!==2)return alt();const h=ich(),z=[],b=S.boost,m=S.missions;
  if(b.xp)z.push(['crown','Heute gibt es doppelte Punkte für alle.']);if(b.gold||b.mygold)z.push(['two-coins','Heute gibt es doppeltes Gold.']);if(b.cheer)z.push(['lyre','Angefeuert! 25 % mehr Punkte bis Mitternacht.']);
  if(h.nose)z.push(['bow-arrow','Deine Nase zuckt: Die nächste Quest bringt sicher Beute.']);if(h.strike)z.push(['crossed-swords','Du hast ausgeholt. Der nächste Treffer zählt doppelt.']);
  if(m.blitz)z.push(['stopwatch',`Blitzaktion! Noch <b data-ende="${m.blitz.ends}">${uhr(m.blitz.ends)}</b>. ${S.heroes.map(x=>`${esc(x.name)} ${m.blitz.done[x.ref]||0}`).join(', ')}`]);
  if(m.raubzug)z.push(['open-treasure-chest',`Raubzug: ${m.raubzug.count} von ${m.raubzug.goal} Quests`]);
  z.push(...omen());
  return stimmen()+z.map(([i,t])=>`<div class="hin">${bild(i,24)}<span>${t}</span></div>`).join('')+(h.cls?'':`<div class="karte"><h3>Was für ein Held bist du?</h3><p>Such dir eine Klasse aus. Sie bringt mehr Punkte in deinem Fachgebiet und ab Stufe 3 eine eigene Kraft.</p><button class="gold gross" data-klassen>Klasse wählen</button></div>`)}
const questZeichen=t=>[t.bounty&&`<small class="gz">${bild('two-coins',16)} Kopfgeld ${t.bounty.gold} Gold${t.bounty.by===S.me?' von dir':` von ${esc(held(t.bounty.by)?.name)}`}</small>`,t.help&&`<small class="gz">${bild('life-buoy',16)} ${t.help===S.me?'Du hast um Hilfe gerufen':`${esc(held(t.help)?.name)} braucht Rettung`}</small>`,S.missions?.doppelschlag?.tasks.includes(t.id)&&`<small class="gz">${bild('crossed-swords',16)} Doppelschlag</small>`].filter(Boolean).join('');
function mehrWelt(t){if(S.v!==2)return'';const h=ich(),k=[];
  if(t.open&&!t.waiting&&h.powers.magier&&h.level>=(h.cls==='magier'?3:15))k.push(`<button data-kraft="magier" data-ziel="${t.id}">Zeitzauber: auf morgen verschieben</button>`);
  if(!t.waiting&&(!t.bounty||t.bounty.by===S.me))k.push(`<button data-kopf="${t.id}">${t.bounty?'Kopfgeld ändern':'Kopfgeld aussetzen'}</button>`);
  if(t.open&&andere().length&&(!t.help||t.help===S.me))k.push(`<button data-hilfe="${t.id}" data-an="${t.help?'':1}">${t.help?'Doch keine Rettung nötig':'Um Rettung bitten'}</button>`);
  if(!t.boss&&t.mode!=='einmalig'&&N.nfc&&N.nfc()!=='nein')k.push(`<button data-kleb="${t.id}">Aufkleber dafür beschreiben</button>`);
  return k.join('')}

/* ---------- Team ---------- */
const bossWort=b=>`<div class="fest"><h2>${esc(b.name)}</h2><p style="font-size:19px">${esc(b.says)}</p></div><button class="gold gross" data-zu>Weiter schrubben</button>`;
const bossSieg=b=>`<div class="fest"><h2>Sieg!</h2><div class="sieg" data-fx="zerfall"><div class="alt">${bild(bossBild,120)}</div><div class="orden">${bild('trophy-cup',92)}</div></div><h1>${esc(b.name)}</h1><p>${esc(b.end)}</p><p class="leise">Für jeden: 50 Punkte, 60 Gold und eine seltene Karte.</p></div><button class="gold gross" data-zu>Verbeugen</button>`;
function Team(){if(S.v!==2)return alt();const b=S.boss,x=b&&bossI(b.id),s=S.season&&aus('saison',S.season);
  const saison=s?`<div class="hin">${bild(s.icon,26)}<span><b>${esc(s.name)}.</b> ${esc(s.text)}</span></div>`:'';
  const boss=b?`<div class="karte bossk ${b.hp<=b.max/4?'wackelt':''}"><div class="mitte2">${gross(x.icon,130)}</div><h2>${esc(x.name)}</h2>${leiste(b.hp,b.max,'rot')}<p><small>${b.hp} von ${b.max} Lebenspunkten</small></p><p>${esc(x.worte[b.stage])}</p>
    <p class="leise">${b.steps?`Noch ${b.steps===1?'ein Teil':b.steps+' Teile'} offen. Solange klammert er sich an die letzten 10 Lebenspunkte. Teile, die es bei euch nicht gibt, kannst du löschen.`:'Alle Teile sind geschafft. Jetzt zählt jede Quest!'}</p>
    <ul class="hiebe">${S.heroes.map(h=>`<li><span>${esc(h.name)}</span><span>${b.hits[h.ref]?.today||0} heute, ${b.hits[h.ref]?.all||0} gesamt</span></li>`).join('')}</ul>${S.heroes.length>1?`<p class="leise">${b.combo?'Der Kombo-Treffer von heute sitzt: 15 Schaden extra.':'Trefft ihr ihn heute alle, gibt es 15 Schaden extra.'}</p>`:''}
    <div class="reihe"><button data-geschichte="${b.id}">Seine Geschichte</button><button data-flucht>Rückzug</button></div></div>`
    :`<h2>Wen fordert ihr heraus?</h2><p class="leise">Ein Boss ist eine große Aufgabe in fünf Teilen. Auch jede normale Quest tut ihm weh.</p><div class="bosse">${S.bosses.map(o=>{const i=aus('bosse',o.id);return `<button data-geschichte="${o.id}" class="${o.free?'':'zu'}">${bild(i.icon,58)}<b>${esc(i.name)}</b><small>${o.back?`Zurück am ${datum(o.back)}`:!o.free?`Kommt zur ${esc(aus('saison',o.season).name)}`:esc(i.wo)}</small>${o.won?`<u>${o.won}×</u>`:''}</button>`}).join('')}</div>${eigeneBosse()}`;
  const m=L.missionen.map(i=>{const l=S.missions[i.id],von=['kombo','rettung'].includes(i.id),solo=i.id==='doppelschlag'&&S.heroes.length<2;let st='';
    if(l)st=i.id==='blitz'?`<p><b data-ende="${l.ends}">${uhr(l.ends)}</b> übrig. ${S.heroes.map(h=>`${esc(h.name)}: ${l.done[h.ref]||0}`).join(', ')}</p>`:i.id==='raubzug'?`${leiste(l.count,l.goal)}<p><small>${l.count} von ${l.goal} Quests</small></p>`:`<p>${l.tasks.map(t=>`${esc(S.tasks.find(y=>y.id===t)?.name||'Erledigt')}: ${l.done[t]?'geschafft von '+l.done[t].map(r=>esc(held(r)?.name)).join(' und '):'offen'}`).join('<br>')}</p>`;
    return `<div class="karte mi">${bild(i.icon,38)}<div><h3>${esc(i.name)}</h3><p>${esc(i.text)}</p>${st}<small>${esc(i.spruch)}</small></div>${von?'':l?`<button data-misstopp="${i.id}">Abbrechen</button>`:`<button class="gold" data-mission="${i.id}" ${!S.mission_free[i.id]||solo?'disabled':''}>${solo?'Braucht zwei Helden':S.mission_free[i.id]?'Starten':i.id==='raubzug'?'Montag wieder':'Morgen wieder'}</button>`}</div>`}).join('');
  return saison+boss+streichHand()+`<h2>Missionen</h2>${m}`}
function geschichte(id){const i=bossI(id),o=S.bosses.find(x=>x.id===id)||{free:true},an=S.boss?.id===id;
  blatt(`<div class="mitte2">${gross(i.icon,140)}</div><h1 style="text-align:center">${esc(i.name)}</h1><p class="leise" style="text-align:center">${esc(i.wo)}</p><p>${esc(i.intro)}</p><h2>${i.schritte.length===5?'Seine fünf':`Die ${i.schritte.length}`} Schwachstellen</h2><ul class="hiebe">${i.schritte.map(s=>`<li>${esc(s)}</li>`).join('')}</ul><div class="knoepfe" style="margin-top:14px">${an||S.boss?'':o.free?`<button class="gold gross" data-fordern="${id}">Herausfordern</button>`:`<button class="gross" disabled>Gerade nicht zu Hause</button>`}${i.own&&!an?`<button data-bauen="${id}">Umbauen</button>`:''}<button class="link" data-zu>${an||S.boss?'Schließen':'Lieber doch nicht'}</button></div>`)}
function duoWahl(){const o=sichtbar().filter(t=>!t.waiting);
  blatt(`<h1>Doppelschlag</h1><p class="leise">Tipp zwei Quests an. Jeder von euch erledigt heute eine davon.</p><form novalidate id="fduo">${o.map(t=>`<label class="wahl"><input type="checkbox" value="${t.id}">${bild(t.icon,28)}<span>${esc(t.name)}</span></label>`).join('')}<p></p><button class="gold gross">Los geht’s</button></form><button class="link" data-zu>Abbrechen</button>`)}

/* ---------- Laden ---------- */
function Laden(){if(S.v!==2)return alt();const h=ich(),da=S.rewards.filter(r=>r.sale&&!(r.titel&&h.titles.includes(r.name.replace('Titel: ','')))).sort((a,b)=>a.price-b.price),offen=S.rewards.filter(r=>!r.sale),g=S.vouchers.filter(v=>!v.used),mein=g.filter(v=>v.who===S.me),ihr=g.filter(v=>v.who!==S.me);
  const zeile=(r,k)=>`<div class="q li">${bild(r.icon,34)}<button class="mitte" data-ware="${r.id}" aria-label="${esc(r.name)} bearbeiten"><b>${esc(r.name)}</b><small>${esc(r.text)}</small></button>${k}</div>`;
  return `<h1>Zum Goldenen Wischmopp</h1><p class="leise">„Anfassen heißt putzen“, sagt der Wirt. Du hast ${h.gold} Gold.</p>${haendlerStand()}${truhe()}
  ${mein.length?`<h2>Deine Gutscheine</h2>${mein.map(v=>`<div class="q li">${bild(v.icon,34)}<div><b>${esc(v.name)}</b><small>${esc(v.text)}</small></div><button class="gold klein" data-loese="${v.id}">Einlösen</button></div>`).join('')}`:''}
  ${ihr.length?`<h2>Vorsicht, die anderen haben</h2>${ihr.map(v=>`<div class="hin">${bild(v.icon,24)}<span>${esc(held(v.who)?.name)}: ${esc(v.name)}</span></div>`).join('')}`:''}
  <h2>Im Regal</h2>${da.map(r=>zeile(r,`<button class="gold" data-kauf="${r.id}" data-preis="${r.price}" ${h.gold<r.price?'data-arm':''} aria-label="${esc(r.name)} für ${r.price} Gold kaufen">${r.price}<span>Gold</span></button>`)).join('')||'<p class="leise">Das Regal ist leer. Gebt unten etwas frei.</p>'}
  ${offen.length?`<h2>Wartet auf Freigabe</h2><p class="leise">Was den anderen betrifft, kommt erst ins Regal, wenn alle zugestimmt haben.</p>${offen.map(r=>zeile(r,r.ok?`<small style="text-align:center">Es fehlt ${r.missing.map(x=>esc(held(x)?.name)).join(', ')}</small>`:`<button class="gold klein" data-frei="${r.id}">Für ${r.price} ok</button>`)).join('')}`:''}
  <div class="knoepfe"><button class="gross" data-vorschlag>Aus Vorschlägen auffüllen</button><button class="gross" data-ware="">Eigene Belohnung ausdenken</button></div>`}
function ware(id){const r=S.rewards.find(x=>x.id===id)||{name:'',icon:'present',price:50,text:'',beide:true};auswahl=r.icon;
  const l=['present','person-in-bed','film-projector','gamepad','hot-meal','bathtub','glowing-hands','cake-slice','musical-notes','forest-camp','ice-cream-cone','coffee-cup','sofa','popcorn','spell-book','chocolate-bar','tv','city-car','trash-can','crown'];
  blatt(`<h1>${id?'Belohnung ändern':'Neue Belohnung'}</h1>${id?'<p class="leise">Nach einer Änderung müssen die anderen neu zustimmen.</p>':''}<form novalidate id="fware" data-id="${id||''}"><label>Name<input type="text" id="wname" maxlength="60" value="${esc(r.name)}"></label><label>Preis in Gold<input type="number" id="wpreis" min="5" max="5000" inputmode="numeric" value="${r.price}"></label><label>Spruch<input type="text" id="wtext" maxlength="160" value="${esc(r.text)}"></label><label class="wahl"><input type="checkbox" id="wbeide" ${r.beide?'checked':''}><span>Betrifft auch die anderen<br><small>Dann müssen alle zustimmen, bevor es ins Regal kommt.</small></span></label><label>Bild<div class="bilder">${bilder([...new Set([r.icon,...l])],r.icon)}</div></label><p class="fehler" id="tfehler" role="alert"></p><button class="gold gross">Speichern</button></form><div class="reihe" style="margin-top:10px"><button data-zu>Abbrechen</button>${id?`<button data-weg="${id}">Aus dem Laden nehmen</button>`:''}</div>`)}
function vorschlaege(){const da=new Set(S.rewards.map(r=>r.id)),l=L.laden.filter(r=>!da.has(r.id));
  blatt(`<h1>Vorschläge des Wirts</h1><p class="leise">${l.length?'Hak an, was ihr euch wirklich gönnen wollt. Preise lassen sich danach ändern.':'Ihr habt schon alles im Laden.'}</p><form novalidate id="fvor">${l.map(r=>`<label class="wahl"><input type="checkbox" value="${r.id}">${bild(r.icon,28)}<span>${esc(r.name)}, ${r.price} Gold<br><small>${esc(r.text)}</small></span></label>`).join('')}<p></p>${l.length?'<button class="gold gross">Ins Regal stellen</button>':''}</form><button class="link" data-zu>Schließen</button>`)}

/* ---------- Held ---------- */
const FREI={2:'Dein erster Titel. Trag ihn mit Fassung.',3:'Deine Spezialkraft ist frei. Du findest sie unter „Held“.',5:'Du kannst jetzt drei Beutekarten anlegen.',8:'Ein Begleiter wartet auf dich.',10:'Du darfst eine Meisterklasse wählen.',15:'Du kannst eine zweite Kraft lernen.',20:'Im Laden liegt ein Gutschein: Der große Wunsch!'};
const freischaltung=n=>FREI[n]?`<p><b>${FREI[n]}</b></p>`:'';
function heldWelt(h){if(S.v!==2)return alt();const k=aus('klassen',h.cls),mei=aus('meister',h.master),z=aus('klassen',h.second),b=aus('begleiter',h.companion),da=Object.keys(h.cards).length;
  const kraft=(c,ab)=>{const n=h.powers[c.id],frei=h.level>=ab;return `<div class="karte kr">${bild(c.icon,38)}<div><h3>${esc(c.kraft)}</h3><small>${esc(c.wirkung)}</small></div><button class="${frei&&n?'gold':''}" data-kraft="${c.id}" ${frei&&n?'':'disabled'}>${!frei?`Ab Stufe ${ab}`:n?'Einsetzen':'Bis Montag müde'}</button></div>`};
  const naechste=Object.keys(FREI).map(Number).find(n=>n>h.level),t=S.trades.filter(x=>x.to===S.me||x.from===S.me);
  return `${t.map(x=>{const g=karte(x.give),w=karte(x.want),fuer=x.to===S.me;return `<div class="karte"><h3>${fuer?`${esc(held(x.from).name)} will tauschen`:`Dein Angebot an ${esc(held(x.to).name)}`}</h3><p>${fuer?`Du bekommst „${esc(g.name)}“${w?` und gibst „${esc(w.name)}“`:'. Geschenkt!'}`:`„${esc(g.name)}“${w?` gegen „${esc(w.name)}“`:' als Geschenk'}`}</p><div class="reihe">${fuer?`<button class="gold" data-tja="${x.id}">Einverstanden</button>`:''}<button data-tnein="${x.id}">${fuer?'Nein danke':'Zurückziehen'}</button></div></div>`}).join('')}
  ${k?`<h2>${esc(mei?mei.name:k.name)}</h2><p class="leise">${esc(mei?mei.text:k.text)}<br>${mei?esc(mei.wirkung):'25 % mehr Punkte'}${mei?.art==='bonus'||!mei?`: ${esc(k.gebiet)}`:''}</p>${kraft(k,3)}${z?kraft(z,15):''}<div class="reihe">${h.level>=10&&!mei?'<button class="gold" data-meister>Meisterklasse wählen</button>':''}${h.level>=15?'<button data-zweite>Zweite Kraft lernen</button>':''}<button data-klassen>Klasse wechseln</button></div>`:'<button class="gold gross" data-klassen>Klasse wählen</button>'}
  <h2>Beute</h2><div class="traegt">${[0,1,2].map(i=>{const c=karte(h.equipped[i]);return c?`<button data-karte="${c.id}">${kartenbild(c,54)}</button>`:`<div class="leer">${bild(h.level<5?'padlock':'card-pick',26)}<small>${h.level<5?'Ab Stufe 5':'Noch frei'}</small></div>`}).join('')}</div><button class="gross" data-album>Album öffnen, ${da} von ${L.karten.length}</button>
  ${b?`<h2>${esc(b.name)}</h2><div class="karte kr">${bild(b.icon,52)}<div><b>${esc(L.begleiter_stufen[h.stage].name)}</b><small style="display:block">${esc(b.saetze[(new Date(S.today).getDate()+h.comp_done)%b.saetze.length])}</small><small>Hilft mit: ${L.begleiter_stufen.slice(0,h.stage+1).map(s=>esc(s.wirkung)).join(', ')}</small>${L.begleiter_stufen[h.stage+1]?leiste(h.comp_done,L.begleiter_stufen[h.stage+1].ab):''}</div></div>`:h.level>=8?'<h2>Begleiter</h2><button class="gold gross" data-begleiter>Begleiter aussuchen</button>':''}
  <h2>Abzeichen</h2><div class="orden2">${L.abzeichen.map(a=>`<button data-orden="${a.id}" class="${h.badges.includes(a.id)?'an':''}" aria-label="${esc(a.name)}">${bild(a.icon,34)}</button>`).join('')}</div>
  ${geheimeOrden(h)}
  ${h.titles.length?`<h2>Titel</h2><div class="reihe">${[null,...h.titles].map(x=>`<button data-titel="${esc(x||'')}" class="${h.own_title===x?'gold':''}">${esc(x||'Nach Stufe')}</button>`).join('')}</div>`:''}
  ${naechste?`<p class="leise" style="margin-top:14px">Stufe ${naechste}: ${esc(FREI[naechste])}</p>`:''}
  ${N.nfc&&N.nfc()!=='nein'?`<h2>Aufkleber</h2><p class="leise">${S.tags.length?`${S.tags.length===1?'Ein Aufkleber ist':S.tags.length+' Aufkleber sind'} im Einsatz.`:'NFC-Aufkleber an Mülleimer oder Waschmaschine kleben, Handy dranhalten, Quest erledigt. Neue beschreibst du im Pool bei der Aufgabe.'}</p>${S.tags.map(x=>`<div class="hin">${bild('radar-sweep',24)}<span>${esc(S.tasks.find(y=>y.id===x.task)?.name)}</span><button data-kweg="${x.tag}">Lösen</button></div>`).join('')}`:''}`}
function klassenWahl(art){const h=ich(),l=art==='meister'?L.meister.filter(m=>m.klasse===h.cls):art==='zweite'?L.klassen.filter(k=>k.id!==h.cls):L.klassen,sperre=art==='klasse'&&h.cls_wait&&h.cls_wait>S.today;
  blatt(`<h1>${{klasse:'Deine Klasse',meister:'Deine Meisterklasse',zweite:'Deine zweite Kraft'}[art]}</h1><p class="leise">${art==='klasse'?(sperre?`Wechseln geht wieder am ${datum(h.cls_wait)}.`:'Wechseln kannst du einmal im Monat. Stufe und Beute bleiben.'):art==='meister'?'Neu wählen geht nur mit einem Klassenwechsel.':'Wechseln kannst du einmal im Monat.'}</p>${l.map(k=>`<button class="karte kl ${k.id===h.cls?'an':''}" data-waehle="${k.id}" data-art="${art}" ${sperre||k.id===h.cls?'disabled':''}>${bild(k.icon,46)}<span><b>${esc(art==='zweite'?k.kraft:k.name)}</b><small>${esc(art==='klasse'?`25 % mehr: ${k.gebiet}`:k.wirkung)}</small>${art==='klasse'?`<small>${esc(k.kraft)}: ${esc(k.wirkung)}</small>`:''}<em>${esc(k.text)}</em></span></button>`).join('')}<button class="link" data-zu>Schließen</button>`)}

/* ---------- Heldensage ---------- */
const kapitelText=k=>`<div class="kapitel"><small>Kapitel ${k.nr}, Woche ab ${datum(k.start)}</small><h2>${esc(k.title)}</h2>${k.text.map(t=>`<p>${esc(t)}</p>`).join('')}</div>`;
const sage=()=>S.v!==2?'':buecher()+(S.chapters.length?`${kapitelText(S.chapters.at(-1))}${S.chapter_count>1?`<button class="gross" data-sage>Alle ${S.chapter_count} Kapitel lesen</button>`:''}`:'<div class="kapitel"><h2>Kapitel 1</h2><p>Die Seiten sind noch leer. Am Montag schreibt sich hier die erste Woche eurer Heldensage, aus dem, was ihr wirklich geschafft habt.</p></div>');

/* ---------- Aufkleber ---------- */
const neuerToken=()=>[...crypto.getRandomValues(new Uint8Array(16))].map(x=>x.toString(16).padStart(2,'0')).join('');
window.geschrieben=(ok,text)=>{if(!schreibt)return;const {token,task}=schreibt;if(!ok){const p=$('#kstand');if(p)p.textContent=text;return}
  schreibt=null;N.brumm();frisch={token,bis:Date.now()+6000};tu('tag_set',{tag:token,task}).then(()=>{zu();melde('Aufkleber fertig. Kleb ihn hin, wo der Staub wohnt.')}).catch(()=>zu())};
let frisch={};
window.aufkleber=t=>{if(t===frisch.token&&Date.now()<frisch.bis)return;if(!S?.me)return melde('Erst anmelden und einen Helden wählen, dann klappt es mit dem Aufkleber.');tab='Quests';zeichne();tu('tag_done',{tag:t,said:eins(JUBEL)})};

/* ---------- Eingaben ---------- */
const sicher=(b,t)=>{if('sicher'in b.dataset)return true;b.dataset.sicher=1;b.textContent=t;b.classList.add('gold');return false};
async function weltKlick(b,D,has){if(await feudelKlick(b,D,has))return true;const gut=(p,t,f)=>p.then(r=>{if(t)melde(typeof t==='function'?t(r):t);f?.(r)}).catch(()=>{});
  if(has('wende')){if(!b.classList.contains('um'))karteAuf(b);b.classList.add('um');N.brumm();return true}
  if(has('album')){album();return true}
  if(has('karte')){karteZeigen(D.karte);return true}
  if(has('anlegen')){gut(tu('equip',{card:D.anlegen,on:!!D.an}),D.an?'Angelegt. Steht dir.':'Abgelegt.',album);return true}
  if(has('verkauf')){if(sicher(b,'Wirklich verkaufen?'))gut(tu('card_sell',{card:D.verkauf}),r=>`Verkauft für ${r.gold} Gold.`,album);return true}
  if(has('spiel')){if(sicher(b,'Jetzt ausspielen?')){const c=karte(D.spiel);zu();gut(tu('play',{card:D.spiel}),r=>r.names?`Auf morgen verschoben: ${r.names.join(', ')}.`:`„${c.name}“ ausgespielt. ${wirkung(c)}.`,r=>{if(r.card)feiere(beuteFest(r.card));if(r.boss?.dead){feiere(bossSieg(r.boss))}})}return true}
  if(has('tausch')){tauschen(D.tausch,D.mit);return true}
  if(has('biete')){zu();gut(tu('trade',{give:D.biete,with:D.mit,want:D.will||null}),`Angebot liegt bei ${held(D.mit).name}.`);return true}
  if(has('tja')){gut(tu('trade_yes',{id:D.tja}),null,r=>feiere(beuteFest(r.card)));return true}
  if(has('tnein')){gut(tu('trade_no',{id:D.tnein}));return true}
  if(has('klassen')){klassenWahl('klasse');return true}if(has('meister')){klassenWahl('meister');return true}if(has('zweite')){klassenWahl('zweite');return true}
  if(has('waehle')){zu();gut(tu({klasse:'cls',meister:'master',zweite:'second'}[D.art],D.art==='meister'?{master:D.waehle}:{cls:D.waehle}),'So sei es. Der Lappen nickt anerkennend.');return true}
  if(has('kraft')){if(D.kraft==='magier'&&!D.ziel){const o=sichtbar().filter(t=>!t.waiting);blatt(`<h1>Zeitzauber</h1><p class="leise">Welche Quest soll morgen wiederkommen?</p>${o.map(t=>`<button class="p" data-kraft="magier" data-ziel="${t.id}">${bild(t.icon,30)}<span><b>${esc(t.name)}</b></span><i></i></button>`).join('')||'<p>Gerade ist nichts offen.</p>'}<button class="link" data-zu>Abbrechen</button>`);return true}
    zu();gut(tu('power',{power:D.kraft,...(D.ziel&&{task:D.ziel})}),r=>`${r.power}! ${aus('klassen',D.kraft).wirkung}`);return true}
  if(has('begleiter')){blatt(`<h1>Wer kommt mit?</h1><p class="leise">Diese Wahl ist für immer. Er wächst mit jeder Quest, die du erledigst.</p>${L.begleiter.map(x=>`<button class="karte kl" data-nimm="${x.id}">${bild(x.icon,52)}<span><b>${esc(x.name)}, ${esc(x.art)}</b><em>${esc(x.saetze[0])}</em></span></button>`).join('')}<button class="link" data-zu>Später</button>`);return true}
  if(has('nimm')){zu();gut(tu('companion',{companion:D.nimm}),`${aus('begleiter',D.nimm).name} zieht ein. Futter ist deine Sache.`);return true}
  if(has('orden')){const a=aus('abzeichen',D.orden),h=ich(),v=a.zaehler==='serie'?h.streak:a.zaehler==='karten'?Object.keys(h.cards).length:h.count[a.zaehler]||0;blatt(`<div class="fest"><div class="orden ${h.badges.includes(a.id)?'':'matt'}">${bild(a.icon,92)}</div><h1>${esc(a.name)}</h1><p>${esc(a.text)}</p>${h.badges.includes(a.id)?'<p class="leise">Schon verdient.</p>':`${leiste(v,a.ziel)}<small>${v} von ${a.ziel}</small>`}</div><button class="gross" data-zu>Schließen</button>`);return true}
  if(has('titel')){gut(tu('title',{title:D.titel||null}));return true}
  if(has('geschichte')){geschichte(D.geschichte);return true}
  if(has('fordern')){zu();gut(tu('boss_start',{boss:D.fordern}),'Die Schwachstellen liegen jetzt bei den Quests.',()=>setTimeout(()=>zuhoeren(s=>s.k.startsWith('vor:')),500));return true}
  if(has('flucht')){if(sicher(b,'Wirklich fliehen?'))gut(tu('boss_flee'),'Geordneter Rückzug. Es sah fast geplant aus.',ordenFeier);return true}
  if(has('mission')){if(D.mission==='doppelschlag')duoWahl();else gut(tu('mission_start',{mission:D.mission}),aus('missionen',D.mission).spruch);return true}
  if(has('misstopp')){if(sicher(b,'Wirklich?'))gut(tu('mission_stop',{mission:D.misstopp}));return true}
  if(has('kauf')){if(has('arm')){melde(`Dir fehlen ${D.preis-ich().gold} Gold. Der Wirt zeigt stumm auf den Besen.`);return true}if(!has('sicher')){b.dataset.sicher=1;b.innerHTML='Kaufen?';return true}gut(tu('buy',{reward:D.kauf,price:+D.preis}),r=>r.titel?`Du bist jetzt ${r.name.replace('Titel: ','')}. Verbeug dich.`:`Gekauft: ${r.name}. Der Gutschein liegt oben im Laden.`,ordenFeier);return true}
  if(has('frei')){gut(tu('reward_ok',{reward:D.frei,on:true}),'Freigegeben. Hoffentlich bereust du das nicht.');return true}
  if(has('loese')){if(sicher(b,'Jetzt?'))gut(tu('redeem',{id:D.loese}),'Eingelöst! Zeig das ruhig herum.');return true}
  if(has('ware')){ware(D.ware);return true}
  if(has('weg')){if(sicher(b,'Wirklich rausnehmen?')){zu();gut(tu('reward_delete',{reward:D.weg}))}return true}
  if(has('vorschlag')){vorschlaege();return true}
  if(has('kopf')){const t=S.tasks.find(x=>x.id===D.kopf),h=ich(),v=h.gold+(t.bounty?.gold||0);blatt(`<h1>Kopfgeld</h1><p>„${esc(t.name)}“ ist nichts für dich? Leg Gold drauf. Wer sie erledigt, bekommt es. Machst du sie doch selbst, bekommst du es zurück.</p><p class="leise">In deinem Beutel: ${v} Gold</p><div class="reihe">${[5,10,20,50].map(n=>`<button class="gold" data-setz="${t.id}" data-gold="${n}" ${v<n?'disabled':''}>${n} Gold</button>`).join('')}</div>${t.bounty?`<div class="knoepfe" style="margin-top:10px"><button data-setz="${t.id}" data-gold="0">Kopfgeld zurücknehmen</button></div>`:''}<button class="link" data-zu>Abbrechen</button>`);return true}
  if(has('setz')){zu();gut(tu('bounty',{task:D.setz,gold:+D.gold}),+D.gold?'Kopfgeld ausgesetzt. Die Jagd ist eröffnet.':'Gold zurück im Beutel.');return true}
  if(has('hilfe')){zu();gut(tu('help',{task:D.hilfe,on:!!D.an}),D.an?'Hilferuf ist raus. Jetzt nur noch leidend gucken.':'Zurückgenommen. Du schaffst das.');return true}
  if(has('sage')){frage({type:'heldenhaus/sage'}).then(l=>blatt(`<h1>Die Heldensage</h1>${[...l].reverse().map(kapitelText).join('')}<button class="gross" data-zu>Buch zuklappen</button>`)).catch(e=>melde(e.message));return true}
  if(has('kleb')){if(N.nfc()==='aus'){melde('NFC ist am Handy ausgeschaltet. Schalte es in den Einstellungen ein und versuch es noch einmal.');return true}const t=S.tasks.find(x=>x.id===D.kleb);blatt(`<div class="fest"><div class="orden">${bild('radar-sweep',92)}</div><h1>Aufkleber beschreiben</h1><p>Halte jetzt einen leeren NFC-Aufkleber hinten ans Handy. Er gehört danach zu „${esc(t.name)}“.</p><p class="leise" id="kstand" role="status">Ich warte …</p></div><button class="gross" data-zu>Abbrechen</button>`);schreibt={token:neuerToken(),task:t.id};N.schreibe(schreibt.token);return true}
  if(has('kweg')){if(sicher(b,'Wirklich?'))gut(tu('tag_delete',{tag:D.kweg}),'Der Aufkleber ist jetzt nur noch Deko.');return true}
  return false}
async function weltFormular(f,e){
  if(await feudelFormular(f,e))return true;
  if(f==='fduo'){const t=[...e.querySelectorAll('input:checked')].map(x=>x.value);if(t.length!==2){melde('Genau zwei Quests, bitte.');throw 0}await tu('mission_start',{mission:'doppelschlag',tasks:t});zu();melde('Doppelschlag läuft. Einer links, einer rechts.');return true}
  if(f==='fvor'){const ids=[...e.querySelectorAll('input:checked')].map(x=>x.value);if(!ids.length){zu();return true}const r=await tu('reward_add',{ids});zu();melde(`${r.added} neue Waren. Jetzt müssen nur noch alle zustimmen.`);return true}
  if(f==='fware'){const id=e.dataset.id,data={name:$('#wname').value,price:parseInt($('#wpreis').value,10)||0,text:$('#wtext').value,beide:$('#wbeide').checked,icon:auswahl};
    await frage({type:'heldenhaus/op',data:{op:id?'reward_edit':'reward_add',op_id:kennung(),...(id&&{reward:id}),data}});zu();melde(id?'Geändert.':'Liegt im Laden.');return true}
  return false}
