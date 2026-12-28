'use strict';
/* Heldenhaus: Oberfläche. Regeln und Spielstand liegen in Home Assistant. */
const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const bild=(n,z=30)=>`<svg aria-hidden="true" width="${z}" height="${z}" viewBox="0 0 512 512">${SYMBOLE[n]||SYMBOLE['tied-scroll']}</svg>`;
const lies=(k,d)=>{try{return JSON.parse(localStorage[k])??d}catch{return d}};
const merk=(k,v)=>{try{localStorage[k]=JSON.stringify(v)}catch{}};
const eins=a=>a[Math.floor(Math.random()*a.length)];
const N=window.Nativ;

let S=lies('stand',null),warte=lies('warte',[]),tab='Quests',bereich='',ws=null,bereit=false,nr=1,versuch=0,anfragen={},auswahl=null,starter=null,startet=false,timer;
const REITER={Quests:'tied-scroll',Team:'spiked-dragon-head',Laden:'shopping-bag',Held:'black-knight-helm',Pool:'cog',Chronik:'open-book'};
const HELDEN=['black-knight-helm','elf-helmet','visored-helm','viking-head','barbarian','witch-face','warlock-hood','cowled'];
const TAGE=['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag'];
const JUBEL=['Der Haushalt verneigt sich.','Irgendwo weint eine Wollmaus.','Das hat keiner gesehen. Wir schon.','Applaus aus der Besteckschublade.','Heldenhaft! Und fast freiwillig.','Der Staubdrache zuckt im Schlaf.'];
let feier=[],schreibt=null;
const LEER=['Alles geschafft! Das Sofa ruft deinen Namen.','Keine Quests mehr. Schnell hinsetzen, bevor eine auftaucht.','Das Haus gehört euch. Bis morgen.'];

/* ---------- Verbindung ---------- */
function verbinde(){
  clearTimeout(timer);const c=JSON.parse(N.konfig());if(!c.angemeldet)return zeichne();
  window.__token=(t,fehler)=>{
    if(!t){if(fehler==='abgemeldet'){N.abmelden();zeichne();return melde('Bitte melde dich noch einmal an.')}return spaeter()}
    const w=ws=new WebSocket(c.adresse.replace(/^http/,'ws')+'/api/websocket');
    w.onmessage=e=>{const m=JSON.parse(e.data);
      if(m.type==='auth_required')w.send(JSON.stringify({type:'auth',access_token:t}));
      else if(m.type==='auth_invalid'){w.close()}
      else if(m.type==='auth_ok'){versuch=0;nr=1;anfragen={};lexDa=false;
        frage({type:'heldenhaus/subscribe'}).then(()=>{bereit=true;schicke()}).catch(x=>{melde(x.code==='unknown_command'||x.code==='nicht_bereit'?'Heldenhaus ist in deinem Home Assistant noch nicht eingerichtet.':x.message);w.close()})}
      else if(m.type==='event'){S=m.event;merk('stand',S);holeLexikon();for(const x of [...ausgeblendet])if(!warte.some(o=>o.task===x))ausgeblendet.delete(x);zeichne();prolog();hausNachfrage();widget()}
      else if(m.type==='result'&&anfragen[m.id]){const[ja,nein]=anfragen[m.id];delete anfragen[m.id];m.success?ja(m.result):nein(m.error)}};
    w.onclose=()=>{if(ws!==w)return;ws=null;bereit=false;for(const[,n]of Object.values(anfragen))n({code:'getrennt',message:'Keine Verbindung.'});anfragen={};zeichne();spaeter()}
  };N.token()}
/* Das Widget auf dem Startbildschirm bekommt den Stand gleich mit */
let wUhr;const widget=()=>{clearTimeout(wUhr);if(N.widget&&S?.me)wUhr=setTimeout(()=>{const o=S.tasks.filter(t=>t.open&&!t.waiting),b=S.boss&&L&&bossI(S.boss.id),h=ich();N.widget(JSON.stringify({offen:o.length,liste:o.slice(0,6).map(t=>({n:t.name,p:t.mine??t.now})),boss:b?.name||'',hp:S.boss?.hp||0,max:S.boss?.max||0,frei:S.v===2&&S.bosses?befreit():0,alle:HAUS().length,held:h.name,stufe:h.level,gold:h.gold,ruhe:!!(h.rest||S.team_rest)}))},800)};
const spaeter=()=>{clearTimeout(timer);timer=setTimeout(verbinde,Math.min(30000,1500*2**Math.min(versuch++,5)))};
function frage(d){return new Promise((ja,nein)=>{if(!ws||ws.readyState!==1)return nein({code:'getrennt',message:'Keine Verbindung zu Home Assistant.'});const id=nr++;anfragen[id]=[ja,nein];ws.send(JSON.stringify({id,...d}))})}
const kennung=()=>crypto.randomUUID?crypto.randomUUID():Date.now()+'-'+Math.random().toString(36).slice(2);

/* Aktionen landen erst in einer Warteschlange. So geht auch ohne Netz nichts verloren. */
const ausgeblendet=new Set(warte.map(o=>o.task));let laeuft=false;
async function tu(op,extra={}){const o={op,op_id:kennung(),...extra};
  if(op==='done'||op==='tag_done'){warte.push(o);merk('warte',warte);if(o.task)ausgeblendet.add(o.task);if(!bereit)melde('Ohne Netz gemerkt. Ich trage es nach, sobald Home Assistant antwortet.');return schicke()}
  try{return await frage({type:'heldenhaus/op',data:o})}catch(e){melde(e.message);throw e}}
async function schicke(){if(laeuft||!bereit)return;laeuft=true;
  while(warte.length&&bereit){const o=warte[0];
    try{const r=await frage({type:'heldenhaus/op',data:o});warte.shift();merk('warte',warte);if(!r.duplicate)gefeiert(o,r)}
    catch(e){if(e.code==='getrennt')break;warte.shift();merk('warte',warte);ausgeblendet.delete(o.task);melde(e.message);zeichne()}}
  laeuft=false}
let feierUhr;
function gefeiert(o,r){N.brumm();if(!r.boss?.dead)setTimeout(()=>treffer(r.boss),250);const auf=r.ups?.find(u=>u.name===ich()?.name),b=r.boss;
  const extra=(b&&!b.dead&&b.damage?` ${b.combo?'Kombo! ':''}Boss: −${b.damage}.`:'')+(r.bounty?' Kopfgeld kassiert!':'')+(r.rescue?' Gerettet!':'');
  melde(`${r.name?r.name+': ':''}+${r.points} Punkte, +${r.gold} Gold.${extra} ${o.said}`,'Rückgängig',()=>tu('undo',{log:r.log}).then(r=>{clearTimeout(feierUhr);feier=[];melde('Zurückgenommen. Wir haben nichts gesehen.');ordenFeier(r)}).catch(()=>{}));
  /* Erst fegen und treffen lassen, dann die Fenster öffnen */
  const fenster=()=>{
  if(b?.says)feiere(bossWort(b));
  if(b?.dead){feiere(bossSieg(b));const land=befreiung(b.id||bossId);if(land)feiere(land);if(b.house)feiere(hausFest());if(S.w===3)feiere(feudelRuft())}
  if(auf)feiere(`<div class="fest"><h2>Aufgestiegen!</h2><div class="zahl" data-fx="stempel">${auf.level}</div><h1>${esc(auf.title)}</h1><p class="leise">Die Fanfare ist gerade im Trockner. Stell sie dir bitte vor.</p>${freischaltung(auf.level)}</div><button class="gold gross" data-zu>Weiter im Staub</button>`);
  for(const x of r.badges||[])feiere(abzeichenFest(x));
  if(r.spoon)feiere(loeffelFest(r.spoon));if(r.card)feiere(beuteFest(r.card));if(b?.card)feiere(beuteFest(b.card));if(r.prank)feiere(streichFund(r.prank))};
  if(still())fenster();else feierUhr=setTimeout(fenster,b&&!b.dead?1200:800)}

/* ---------- Anzeige ---------- */
let mt;function melde(t,knopf,f){clearTimeout(mt);$('#meldung').innerHTML=`<div><span>${esc(t)}</span>${knopf?`<button>${knopf}</button>`:''}</div>`;if(knopf)$('#meldung button').onclick=()=>{$('#meldung').innerHTML='';f()};mt=setTimeout(()=>$('#meldung').innerHTML='',knopf?8000:5000)}
const ich=()=>S?.heroes.find(h=>h.ref===S.me);
const held=r=>S.heroes.find(h=>h.ref===r);
const tage=d=>Math.round((new Date(d+'T12:00')-new Date(S.today+'T12:00'))/864e5);
const wann=t=>{if(t.paused)return'Pausiert';if(t.open)return tage(t.due)<0?`Seit ${-tage(t.due)===1?'gestern':-tage(t.due)+' Tagen'} fällig`:'Heute dran';if(!t.due)return t.mode==='haus'?'Wartet auf das Haus':'Wartet, bis du sie holst';const n=tage(t.due);return n<=0?'Schonzeit':n===1?'Morgen':n<7?TAGE[(new Date(t.due+'T12:00').getDay()+6)%7]:`In ${n} Tagen`};
const rhythmus=t=>({einmalig:'Einmalig',bedarf:'Bei Bedarf',haus:'Meldet das Haus',nach:t.every===1?'Einen Tag nach dem Erledigen':`${t.every} Tage nach dem Erledigen`,zufall:`Zufällig, etwa alle ${t.every} Tage`,fest:t.weekday!=null?(t.every===7?`Jeden ${TAGE[t.weekday]}`:`Alle ${t.every/7} Wochen, ${TAGE[t.weekday]}`):t.every===1?'Täglich':`Alle ${t.every} Tage`})[t.mode];
/* Der Spruch bleibt für einen Durchgang gleich und wechselt beim nächsten. */
const spruch=t=>{if(!t.jokes.length)return'';let h=0;for(const c of t.id+t.due)h=(h*31+c.charCodeAt(0))>>>0;return t.jokes[h%t.jokes.length]};
const leiste=(v,m,c='')=>`<div class="leiste ${c}"><i style="width:${m?Math.min(100,v/m*100):0}%"></i></div>`;
const sichtbar=()=>S.tasks.filter(t=>t.open&&!ausgeblendet.has(t.id)).sort((a,b)=>a.waiting-b.waiting||a.due.localeCompare(b.due)||b.now-a.now);

function zeichne(){wetter();setTimeout(schmutz,0);const c=JSON.parse(N.konfig()),k=$('#kopf'),r=$('#reiter'),s=$('#sicht');
  if(!c.angemeldet){k.innerHTML=r.innerHTML='';if(!$('#anmelden'))s.innerHTML=anmeldung(c);return}
  if(!S){k.innerHTML=r.innerHTML='';s.innerHTML=`<div class="start"><h1>Einen Moment</h1><p class="leise">Ich klopfe bei deinem Home Assistant an.</p><button class="link" data-ab>Andere Adresse verwenden</button></div>`;return}
  if(!S.me){k.innerHTML=r.innerHTML='';if(!$('#neuheld'))s.innerHTML=neuerHeld();return}
  if(startet){k.innerHTML=r.innerHTML='';return}
  k.innerHTML=S.heroes.map(h=>`<div class="he ${h.ref===S.me?'ich':''} ${h.rest?'ruht':''}">${bild(h.icon,34)}<span><b>${esc(h.name)}</b><small>${h.rest?'Schonzeit':h.gold+' Gold'}</small>${leiste(h.inside,h.need)}</span><strong aria-label="Stufe ${h.level}">${h.level}</strong></div>`).join('')+'<button class="frag" data-hilfebuch aria-label="Handbuch öffnen">?</button>';
  const fragen=S.pending.filter(p=>p.to===S.me).length;
  r.innerHTML=Object.entries(REITER).map(([n,i])=>`<button role="tab" data-tab="${n}" aria-selected="${n===tab}">${bild(i,28)}${n}${(n==='Quests'&&fragen)||(n==='Held'&&tauschFuerMich())||(n==='Laden'&&freigabeFuerMich())?`<u>${n==='Quests'?fragen:n==='Held'?tauschFuerMich():freigabeFuerMich()}</u>`:''}</button>`).join('');
  s.innerHTML=(bereit?'':`<div class="netz">Keine Verbindung. Du siehst den letzten Stand, abhaken geht trotzdem.${warte.length?` ${warte.length} warten aufs Nachtragen.`:''}</div>`)+(S.v===2&&!L?'<div class="start"><p class="leise">Ich blättere noch im Regelbuch …</p></div>':{Quests,Team,Laden,Pool,Held,Chronik}[tab]())}

const anmeldung=c=>`<div class="start" id="anmelden"><div class="drache">${drache()}</div><h1>Heldenhaus</h1><p>Der Haushalt ruft. Er ruft schon länger.</p><form novalidate id="fadr"><label>Adresse deines Home Assistant<input type="url" id="adr" inputmode="url" autocapitalize="off" autocorrect="off" placeholder="https://…" value="${esc(c.adresse||'')}"></label><p class="leise" style="margin-top:8px">Dieselbe Adresse, mit der du HA von unterwegs öffnest. Melde dich gleich mit deinem eigenen Zugang an, er bestimmt deinen Helden.</p><p class="fehler" id="afehler" role="alert"></p><button class="gold gross">Anmelden</button></form></div>`;
const neuerHeld=()=>`<div class="start" id="neuheld"><h1>Wer bist du?</h1><p>Dieses Handy bekommt jetzt seinen Helden.</p><form novalidate id="fheld"><label>Heldenname<input type="text" id="hname" maxlength="20" autocomplete="off"></label><label>Dein Helm<div class="bilder" id="hbild">${bilder(HELDEN,HELDEN[0])}</div></label><p></p><button class="gold gross">Ins Abenteuer</button></form>${zurueckholen()}</div>`;
const bilder=(l,an)=>l.map(i=>`<button type="button" data-bild="${i}" aria-label="${i}" aria-pressed="${i===an}">${bild(i,34)}</button>`).join('');
const drache=()=>`<svg aria-hidden="true" width="236" height="236" viewBox="0 0 512 512"><defs><linearGradient id="dg" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#ffd08a"/><stop offset=".3" stop-color="#e0591f"/><stop offset=".7" stop-color="#7a200d"/><stop offset="1" stop-color="#1c0d08"/></linearGradient></defs>${SYMBOLE['spiked-dragon-head'].replaceAll('currentColor','url(#dg)')}</svg>`;

function Quests(){
  const h=ich(),ruhe=h.rest||S.team_rest,o=sichtbar(),heute=S.log.filter(e=>e.ts.slice(0,10)===S.today).length;
  const fragen=S.pending.filter(p=>p.to===S.me).map(p=>`<div class="karte"><h3>Zusammen gemacht?</h3><p>${esc(held(p.from)?.name)} sagt, ihr habt „${esc(p.name)}“ gemeinsam erledigt.</p><div class="reihe"><button class="gold" data-ja="${p.id}">Stimmt, je +${Math.ceil(p.points/2)}</button><button data-nein="${p.id}">Ich war das nicht</button></div></div>`).join('');
  const kopf=questKopf(ruhe,heute,o.length);
  if(ruhe)return kopf+fragen+`<button class="gross" data-tab="Held">Schonzeit ansehen</button>`;
  return kopf+fragen+(o.map(t=>`<div class="q" data-q="${t.id}">${bild(t.icon,38)}<button class="mitte" data-mehr="${t.id}" aria-label="${esc(t.name)}, mehr"><b>${esc(t.name)}</b>${tage(t.due)<0?`<small class="spaet">${wann(t)}, gibt mehr Punkte</small>`:''}${questZeichen(t)}<small>${esc(spruch(t))}</small></button>${t.waiting?'<small>Wartet auf Bestätigung</small>':`<button class="gold" data-do="${t.id}" aria-label="${esc(t.name)} erledigt">+${t.mine??t.now}<span>Erledigt</span></button>`}</div>`).join('')||`<div class="karte" style="text-align:center"><h3>${LEER[new Date(S.today).getDate()%3]}</h3></div>`)}

function Pool(){const b=[...new Set(S.tasks.map(t=>t.area))].sort((a,z)=>a.localeCompare(z,'de'));if(bereich&&!b.includes(bereich))bereich='';
  const l=S.tasks.filter(t=>!bereich||t.area===bereich).sort((a,z)=>a.paused-z.paused||z.open-a.open||(a.due||'9').localeCompare(z.due||'9')||a.name.localeCompare(z.name,'de'));
  return `<button class="gold gross" data-neu>Neue Aufgabe</button><p></p><div class="filter">${['',...b].map(x=>`<button data-ber="${esc(x)}" aria-pressed="${x===bereich}">${esc(x||'Alle')}</button>`).join('')}</div>${l.map(t=>`<button class="p ${t.paused?'pausiert':''}" data-mehr="${t.id}">${bild(t.icon,30)}<span><b>${esc(t.name)}</b><small>${wann(t)}. ${rhythmus(t)}</small></span><i>${t.points}</i></button>`).join('')||'<p class="leise">Der Pool ist leer. Verdächtig sauber hier.</p>'}<button class="link" data-paket>Aufgaben aus dem Startpaket holen</button>`}

function Held(){const h=ich();
  return `<div class="held"><div class="bild">${bild(h.icon,74)}</div><h1>${esc(h.name)}</h1><p>${esc(h.title)}, Stufe ${h.level}</p>${leiste(h.inside,h.need)}<small>Noch ${h.need-h.inside} Punkte bis Stufe ${h.level+1}</small><div class="zahlen"><div><b>${h.gold}</b><small>Gold</small></div><div><b>${h.streak}</b><small>${h.streak===1?'Tag':'Tage'} in Folge</small></div><div><b>${h.done}</b><small>Quests</small></div></div></div>${heldWelt(h)}
  <h2>Schonzeit</h2><p class="leise">Für Krankheit und Urlaub. Deine Serie bleibt stehen, und danach wartet kein Berg.</p><div class="reihe"><button data-ruhe class="${h.rest?'gold':''}">${h.rest?'Meine beenden':'Nur für mich'}</button><button data-wir class="${S.team_rest?'gold':''}">${S.team_rest?'Für alle beenden':'Für uns alle'}</button></div>
  <h2>Einstellungen</h2><div class="reihe"><button data-ich>Name und Helm ändern</button><button data-hilfebuch>Handbuch</button><button data-raeume>Räume ändern</button><button data-bewegung>Animationen ${still()?'einschalten':'ausschalten'}</button><button data-neuanfang>Neu anfangen</button><button data-ab>Abmelden</button></div>${zurueckholen()}<p class="leise" style="margin-top:18px">Heldenhaus ${esc(N.version())}<br>Nils Oldenburg · Nordlogic<br>Symbole: game-icons.net, CC BY 3.0. Schriften: Cinzel und Spectral, OFL. Code: MIT-Lizenz.</p>`}

const zurueckholen=()=>S.reset?`<div class="karte" style="margin-top:14px"><h3>${esc(S.reset.by)} hat neu angefangen</h3><p class="leise">Der alte Stand liegt noch eine Woche bereit. Holst du ihn zurück, geht verloren, was seitdem dazukam.</p><button data-altstand>Alten Stand zurückholen</button></div>`:'';
function Chronik(){let tag='';const satz=['stellte sich der Aufgabe','rang nieder:','bezwang im Alleingang','erledigte ohne Murren (fast)','trat an gegen'];
  return `<h1>Chronik</h1><p class="leise">Nichts davon ist übertrieben. Kaum etwas.</p>`+sage()+([...S.log].reverse().map(e=>{const d=e.ts.slice(0,10),n=tage(d),kopf=d===tag?'':`<h2>${n===0?'Heute':n===-1?'Gestern':new Date(d+'T12:00').toLocaleDateString('de-DE',{weekday:'long',day:'numeric',month:'long'})}</h2>`;tag=d;
    if(e.kind)return `${kopf}<div class="log ereignis">${bild({boss:'crossed-swords',sieg:'trophy-cup',laden:'shopping-bag',mission:'hourglass',karte:'card-pick',haus:'sun',truhe:'open-treasure-chest',streich:'jester-hat',bau:'brick-pile'}[e.kind]||'tied-scroll',24)}<span>${esc(e.said)}</span></div>`;
    const w=e.who.map(x=>held(x)?.name).filter(Boolean),i=parseInt(e.id.slice(0,4),16)%satz.length;
    return `${kopf}<div class="log"><b>${esc(w.join(' und ')||'Ein Unbekannter')}</b> ${w.length>1?'besiegten gemeinsam':satz[i]} „${esc(e.name)}“${w.length>1?`, je +${e.points}`:`, +${e.points}`}. <span class="leise">${esc(e.said)}</span>${Object.entries(e.cards||{}).map(([r,c])=>` <em>${esc(held(r)?.name)} fand „${esc(karte(c)?.name)}“.</em>`).join('')}${e.undo?` <button class="link" data-undo="${e.id}">Zurücknehmen</button>`:''}</div>`}).join('')||'<p>Noch ist diese Seite leer. Wie der Wäschekorb, nur andersherum.</p>')}

/* ---------- Blätter ---------- */
function blatt(h){$('#blatt').innerHTML=`<div role="dialog" aria-modal="true">${h}</div>`;$('#blatt').hidden=false;glanzBlatt()}
const zu=()=>{plan=null;$('#blatt').hidden=true;$('#blatt').innerHTML='';auswahl=null;if(schreibt){schreibt=null;N.schreibStopp?.()}if(feier.length)blatt(feier.shift())};
const feiere=h=>{if($('#blatt').hidden)blatt(h);else feier.push(h)};
function mehr(id){const t=S.tasks.find(x=>x.id===id);if(!t)return;const andere=S.heroes.filter(h=>h.ref!==S.me);
  blatt(`<h1>${esc(t.name)}</h1><p class="leise">${wann(t)}. ${rhythmus(t)}. ${t.open?t.now:t.points} Punkte.</p><div style="display:grid;gap:10px">${t.open&&!t.waiting&&!ich().rest?andere.map(h=>`<button class="gold" data-zus="${t.id}" data-mit="${h.ref}">Zusammen mit ${esc(h.name)} gemacht</button>`).join(''):''}${t.open?'':`<button class="gold" data-hol="${t.id}">Jetzt hervorholen</button>`}${mehrWelt(t)}<button data-edit="${t.id}">Bearbeiten</button><button data-pause="${t.id}" data-an="${t.paused?'':1}">${t.paused?'Pause beenden':'Pausieren'}</button><button class="link" data-zu>Schließen</button></div>`)}
const ALLE=Object.keys(SYMBOLE).filter(n=>!['plain-circle','cancel','check-mark','backward-time','crown','padlock',...HELDEN.slice(0,5)].includes(n));
function bearbeite(id){const t=id?S.tasks.find(x=>x.id===id):{name:'',area:bereich||'Wohnen',icon:'broom',points:20,mode:'nach',every:7,weekday:null,jokes:[],cheer:''};auswahl=t.icon;
  const M={fest:'Fester Rhythmus',nach:'Ab Erledigung',zufall:'Zufällig',bedarf:'Bei Bedarf, von Hand',haus:'Meldet das Haus',einmalig:'Einmalig'};
  blatt(`<h1>${id?'Aufgabe ändern':'Neue Aufgabe'}</h1><form novalidate id="faufg" data-id="${id||''}"><label>Name<input type="text" id="tname" maxlength="60" value="${esc(t.name)}"></label><label>Bereich<input type="text" id="tber" maxlength="30" list="lber" value="${esc(t.area)}"><datalist id="lber">${[...new Set(S.tasks.map(x=>x.area))].map(x=>`<option value="${esc(x)}">`).join('')}</datalist></label>
  <label>Punkte<select id="tpkt">${[...new Set([5,10,20,30,40,50,75,100,t.points])].sort((a,b)=>a-b).map(p=>`<option ${p===t.points?'selected':''}>${p}</option>`).join('')}</select></label>
  <label>Wie oft taucht sie auf?<select id="tmod">${Object.entries(M).map(([k,v])=>`<option value="${k}" ${k===t.mode?'selected':''}>${v}</option>`).join('')}</select></label><p class="leise" id="terk" style="margin-top:6px"></p>
  <label id="lalle">Abstand in Tagen<input type="number" id="talle" min="1" max="366" inputmode="numeric" value="${t.every}"></label><label id="ltag">Wochentag<select id="ttag"><option value="">Egal</option>${TAGE.map((d,i)=>`<option value="${i}" ${i===t.weekday?'selected':''}>${d}</option>`).join('')}</select></label>
  <label class="wahl"><input type="checkbox" id="tteam" ${t.team?'checked':''}>${bild('shaking-hands',28)}<span>Machen wir zusammen<br><small>Eine Team-Quest. Erledigt ihr sie zu zweit, bekommt jeder die vollen Punkte.</small></span></label><label>Eigene Sprüche, einer pro Zeile<textarea id="tspr" rows="3">${esc(t.jokes.join('\n'))}</textarea></label><label>Bild<div class="bilder">${bilder(ALLE,t.icon)}</div></label><p class="fehler" id="tfehler" role="alert"></p><button class="gold gross">Speichern</button></form><div class="reihe" style="margin-top:10px"><button data-zu>Abbrechen</button>${id?`<button data-del="${id}">Löschen</button>`:''}</div>`);modus()}
const teamFrage=t=>blatt(`<div class="mitte2">${bild('shaking-hands',76)}</div><h1 style="text-align:center">${esc(t.name)}</h1><p style="text-align:center">Das ist eine Team-Quest. Zu zweit bekommt jeder die vollen Punkte.</p><div class="knoepfe">${S.heroes.filter(h=>h.ref!==S.me&&!h.rest).map(h=>`<button class="gold gross" data-zus="${t.id}" data-mit="${h.ref}">Zusammen mit ${esc(h.name)}</button>`).join('')}<button class="gross" data-do="${t.id}" data-allein>Ich war allein, +${t.mine??t.now}</button><button class="link" data-zu>Noch nicht fertig</button></div>`);
function modus(){const m=$('#tmod').value;$('#lalle').hidden=!['fest','nach','zufall'].includes(m);$('#ltag').hidden=m!=='fest';$('#terk').textContent={fest:'Kommt im festen Abstand wieder, egal wann ihr sie erledigt.',nach:'Die Zeit läuft erst ab dem letzten Erledigen.',zufall:'Überraschung! Ungefähr in diesem Abstand.',bedarf:'Schläft im Pool, bis einer sie hervorholt.',haus:'Eine Automation in Home Assistant holt sie hervor. Von Hand geht es auch.',einmalig:'Erledigt und weg.'}[m]}
async function neueAufgaben(r){try{starter=await frage({type:'heldenhaus/starter'})}catch{return 0}const da=new Set(S.tasks.map(t=>t.source));return starter.filter(t=>passt(t,r)&&!da.has(t.id)).length}
/* Aufgaben, die nur zu bestimmten Räumen gehören; mit r nur die neuen für diese Räume */
const passt=(t,r)=>r?(t.zimmer?r[0].includes(t.zimmer)&&!r[1]?.includes(t.zimmer):t.area==='Flur'||!r[1]&&t.area==='Schlafzimmer'):!t.zimmer||!S?.rooms||S.rooms.includes(t.zimmer);
async function paket(erster,nur=null){try{starter=await frage({type:'heldenhaus/starter'})}catch(e){melde(e.message);return}
  const da=new Set(S?.tasks.map(t=>t.source)),l=starter.filter(t=>!da.has(t.id)&&passt(t,nur));let b='';
  const h=`<h1>${erster?'Womit fangt ihr an?':nur?'Passend zu euren Räumen':'Startpaket'}</h1><p class="leise">${l.length?nur?'Diese Aufgaben sind neu. Hak an, was ihr haben wollt.':'Tipp weg, was es bei euch nicht gibt. Alles lässt sich später im Pool ändern.':'Ihr habt schon alles übernommen.'}</p><form novalidate id="fpaket">${l.map(t=>{const k=t.area!==b?`<h2>${esc(t.area)}</h2>`:'';b=t.area;return`${k}<label class="wahl"><input type="checkbox" value="${t.id}" ${erster?'checked':''}>${bild(t.icon,28)}<span>${esc(t.name)}<br><small>${t.points} Punkte. ${rhythmus(t)}${t.team?'. Team-Quest':''}</small></span></label>`}).join('')}<p></p>${l.length?'<button class="gold gross">Übernehmen</button>':''}</form><button class="link" data-zu data-fertig>${erster?'Ohne Startpaket beginnen':'Schließen'}</button>`;
  if(erster){$('#kopf').innerHTML=$('#reiter').innerHTML='';$('#sicht').innerHTML=h;$('#sicht').scrollTop=0}else blatt(h)}

/* ---------- Eingaben ---------- */
document.addEventListener('click',async e=>{const b=e.target.closest('button');if(e.target===$('#blatt'))return zu();if(!b)return;const D=b.dataset,has=k=>k in D;
  if(has('fertig')){startet=false}
  if(glanzKlick(b,D,has)||bauKlick(b,D,has)||await weltKlick(b,D,has))return;
  if(has('zu')){zu();zeichne();return prolog()}
  if(has('tab')){tab=D.tab;zeichne();$('#sicht').scrollTop=0}
  else if(has('ber')){bereich=D.ber;zeichne()}
  else if(has('do')){const t=S.tasks.find(x=>x.id===D.do);if(!t)return;if(t.team&&S.heroes.length>1&&!has('allein'))return teamFrage(t);const zeile=$(`.q[data-q="${t.id}"]`);if(!$('#blatt').hidden)zu();b.disabled=true;wegwischen(zeile);zeile?.classList.add('weg');const said=t.cheer||eins(JUBEL);setTimeout(()=>{tu('done',{task:t.id,due:t.due,said});zeichne()},220)}
  else if(has('mehr'))mehr(D.mehr)
  else if(has('neu'))bearbeite();else if(has('edit'))bearbeite(D.edit);else if(has('paket'))paket(false)
  else if(has('bild')){auswahl=D.bild;b.parentElement.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b))}
  else if(has('zus')){const t=S.tasks.find(x=>x.id===D.zus);zu();tu('together',{task:t.id,due:t.due,with:D.mit,said:t.cheer||eins(JUBEL)}).then(()=>melde(`Jetzt muss ${held(D.mit).name} nur noch zustimmen.`)).catch(()=>{})}
  else if(has('ja'))tu('confirm',{id:D.ja}).then(r=>gefeiert({said:'Teamarbeit! Der Drache schwitzt.'},r)).catch(()=>{})
  else if(has('nein'))tu('decline',{id:D.nein}).catch(()=>{})
  else if(has('hol')){zu();tu('open',{task:D.hol}).then(()=>melde('Liegt jetzt bei den Quests. Viel Vergnügen.')).catch(()=>{})}
  else if(has('pause')){zu();tu('pause',{task:D.pause,on:!!D.an}).catch(()=>{})}
  else if(has('undo'))tu('undo',{log:D.undo}).catch(()=>{})
  else if(has('del')){if(!has('sicher')){b.dataset.sicher=1;b.textContent='Wirklich löschen?';b.classList.add('gold');return}zu();tu('task_delete',{task:D.del}).catch(()=>{})}
  else if(has('ruhe'))tu('rest',{on:!ich().rest}).catch(()=>{});else if(has('wir'))tu('team_rest',{on:!S.team_rest}).catch(()=>{})
  else if(has('ich')){auswahl=ich().icon;blatt(`<h1>Dein Held</h1><form novalidate id="fich"><label>Name<input type="text" id="hname" maxlength="20" value="${esc(ich().name)}"></label><label>Helm<div class="bilder">${bilder(HELDEN,auswahl)}</div></label><p></p><button class="gold gross">Speichern</button></form><button class="link" data-zu>Abbrechen</button>`)}
  else if(has('neuanfang'))blatt(`<h1>Neu anfangen</h1><p>Das gilt für alle Helden, nicht nur für dich. Sprecht euch kurz ab. Eine Woche lang lässt es sich zurücknehmen.</p><div style="display:grid;gap:10px"><button data-reset="punkte"><b>Nur Punkte und Chronik</b><br><small>Helden und Aufgaben bleiben, alle starten wieder bei Stufe 1</small></button><button data-reset="alles"><b>Alles auf Anfang</b><br><small>Auch Helden und Aufgaben. Ihr richtet die App neu ein.</small></button><button class="link" data-zu>Doch nicht</button></div>`)
  else if(has('reset')){if(!has('sicher')){document.querySelectorAll('[data-reset]').forEach(x=>{delete x.dataset.sicher;x.classList.remove('gold')});b.dataset.sicher=1;b.classList.add('gold');b.firstElementChild.textContent='Wirklich? Noch einmal tippen';return}zu();warte=[];merk('warte',warte);ausgeblendet.clear();$('#sicht').innerHTML='';tab='Quests';tu('reset',{scope:D.reset}).then(()=>melde('Alles auf Anfang. Der Staub ist geblieben.')).catch(()=>zeichne())}
  else if(has('altstand')){if(!has('sicher')){b.dataset.sicher=1;b.classList.add('gold');b.textContent='Wirklich zurückholen?';return}$('#sicht').innerHTML='';tu('unreset').then(()=>melde('Da ist alles wieder. Als wäre nichts gewesen.')).catch(()=>zeichne())}
  else if(has('ab')){if(S?.me&&!has('sicher')){b.dataset.sicher=1;b.textContent=warte.length?`${warte.length} Quests gehen verloren. Trotzdem?`:'Wirklich abmelden?';return}
    N.widget?.('');N.abmelden();const w=ws;ws=null;bereit=false;w?.close();clearTimeout(timer);S=null;warte=[];ausgeblendet.clear();localStorage.clear();$('#sicht').innerHTML='';zeichne()}});
document.addEventListener('change',e=>{if(e.target.id==='tmod')modus()});
document.addEventListener('submit',async e=>{e.preventDefault();const f=e.target.id,k=e.target.querySelector('button.gross');
  if(f==='fadr'){let a=$('#adr').value.trim();if(a&&!/^https?:/i.test(a))a='https://'+a;try{const u=new URL(a);if(u.protocol!=='https:')throw 0;$('#afehler').textContent='';N.anmelden(u.origin)}catch{$('#afehler').textContent='Das sieht nicht nach einer sicheren Adresse aus. Sie muss mit https:// beginnen.'}return}
  k.disabled=true;try{
    if(await weltFormular(f,e.target))return;
    if(f==='fheld'){startet=!S.tasks.length;await tu('join',{name:$('#hname').value,icon:auswahl||HELDEN[0]});auswahl=null;if(startet)hausFrage(true);else zeichne()}
    else if(f==='fhaus'){const erster=startet,rooms=plan,vorher=S.rooms;const r=await tu('rooms',{rooms});S.rooms=rooms;plan=null;if(erster)return void await paket(true);zu();zeichne();if(r.house)feiere(hausFest());const n=await neueAufgaben([rooms,vorher]);if(n)paket(false,[rooms,vorher]);else melde('Umgebaut! Die Karte stimmt wieder.')}
    else if(f==='fpaket'){const ids=[...e.target.querySelectorAll('input:checked')].map(x=>x.value);const r=await tu('starter',{ids});startet=false;zu();tab='Quests';zeichne();$('#sicht').scrollTop=0;prolog();melde(`${r.added===1?"Eine Aufgabe":r.added+" Aufgaben"} übernommen. Möge der Lappen mit euch sein.`)}
    else if(f==='fich'){await tu('hero',{name:$('#hname').value,icon:auswahl});zu()}
    else if(f==='faufg'){const alt=S.tasks.find(x=>x.id===e.target.dataset.id),m=$('#tmod').value,tg=$('#ttag').value;let ev=parseInt($('#talle').value,10)||1;if(m==='fest'&&tg!=='')ev=Math.max(7,Math.round(ev/7)*7);
      const data={name:$('#tname').value,area:$('#tber').value,icon:auswahl,points:+$('#tpkt').value,mode:m,every:ev,weekday:m==='fest'&&tg!==''?+tg:null,team:$('#tteam').checked,jokes:$('#tspr').value.split('\n').map(x=>x.trim()).filter(Boolean).slice(0,5),cheer:alt?.cheer||''};
      const r=await frage({type:'heldenhaus/op',data:{op:alt?'task_edit':'task_add',op_id:kennung(),...(alt&&{task:alt.id}),data}});if(!r)throw 0;zu();melde(alt?'Geändert.':'Aufgenommen. Irgendwer muss es ja machen.')}
  }catch(x){startet=startet&&!!S?.me;if(k)k.disabled=false;const tf=$('#tfehler');if(tf&&x?.message)tf.textContent=x.message}});
window.zurueck=()=>{if(!$('#blatt').hidden){zu();return true}if(S?.me&&tab!=='Quests'){tab='Quests';zeichne();return true}return false};
window.angemeldet=()=>{$('#sicht').innerHTML='';zeichne();verbinde()};
window.aufgewacht=()=>{if(!ws||ws.readyState>1){versuch=0;verbinde()}};
zeichne();verbinde();
{const t=N.wartend?.();if(t)aufkleber(t)}
