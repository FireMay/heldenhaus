// Heldenhaus im Dashboard, nur zum Anschauen. Symbol: game-icons.net, CC BY 3.0
(()=>{
const DRACHE=__DRACHE__;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const STIL=`:host{display:block}ha-card{display:block;padding:0;overflow:hidden;background:radial-gradient(620px 420px at 74% 16%,#6b240e,#1d110c 66%,#0d0908)!important;border:1px solid rgba(255,214,138,.18)!important;border-radius:22px!important;color:#f5e4c3;container-type:inline-size}
h1,h2,b.n,.st{font-family:Georgia,'Noto Serif',serif;font-weight:700}h1{font-size:26px;line-height:1.15;margin:0}h2{font-size:18px;margin:0 0 10px;color:#ffd68a}small{color:#cdb48d;font-size:14px}
.o{display:grid;grid-template-columns:minmax(0,1fr) 210px;align-items:center;padding:22px 22px 6px}.o svg{width:230px;height:200px;justify-self:end}.o .z{font:700 60px/1 Georgia,'Noto Serif',serif;color:#ffd68a;margin:12px 0 2px}
.h{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;padding:12px 22px}.k{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);border-radius:16px;padding:14px 16px}
.r{display:flex;justify-content:space-between;align-items:center;gap:12px}.n{font-size:19px;display:block}.st{font-size:40px;line-height:1;color:#ffd68a}.b{height:10px;border-radius:6px;background:#0b0706;margin:10px 0 7px;overflow:hidden}.b i{display:block;height:100%;background:linear-gradient(90deg,#a56f26,#f4cf80)}
.u{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;padding:4px 22px 22px}ul{list-style:none;margin:0;padding:0}li{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-top:1px solid rgba(255,255,255,.08);line-height:1.3}li:first-child{border:0}li span:last-child{color:#ffd68a;font-weight:600;white-space:nowrap}li small{display:block}
@container (max-width:460px){.o{grid-template-columns:minmax(0,1fr) 120px;padding:18px 16px 4px}.o svg{width:140px;height:130px}h1{font-size:22px}.h,.u{padding-left:16px;padding-right:16px}}`;
class Karte extends HTMLElement{
  setConfig(c){this._c=c}
  getCardSize(){return 9}
  getGridOptions(){return{columns:'full',min_columns:6}}
  set hass(h){this._h=h;
    const o=h.states[this._c.entity||'sensor.heldenhaus_offene_quests'],
      b=h.states['sensor.heldenhaus_boss'],l=Object.values(h.states).filter(s=>s.entity_id.startsWith('sensor.heldenhaus_')&&s.attributes.held),k=[o,b,...l].map(s=>s?.last_updated).join()+l.map(s=>s.state);
    if(k===this._k)return;this._k=k;this.zeichne(o,l,b?.attributes,b?.state)}
  zeichne(o,l,b,bn){if(!this.shadowRoot)this.attachShadow({mode:'open'});
    const boss=b&&b.lebenspunkte!=null,a=o?.attributes||{},q=a.quests||[],z=a.zuletzt||[],weg=!o||o.state==='unavailable',n=weg?'–':o.state;
    const zeit=t=>{const d=new Date(t),h=d.toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'});return d.toDateString()===new Date().toDateString()?h:d.toLocaleDateString('de-DE',{weekday:'short'})+' '+h};
    const spruch=weg?'Keine Nachricht aus dem Keller.':boss&&!a.schonzeit?esc(b.spruch):a.schonzeit?'Schonzeit. Auch der Drache hat Urlaub.':!l.length?'Noch kein Held in Sicht. Die App wartet.':+n===0?'Alles geschafft. Der Staubdrache ist beleidigt.':+n>8?'Der Staubdrache reckt sich schon.':'Der Staubdrache schnarcht noch.';
    this.shadowRoot.innerHTML=`<style>${STIL}</style><ha-card><div class="o"><div><h1>Heldenhaus</h1><div class="z">${esc(n)}</div><div>${n==='1'?'offene Quest':'offene Quests'}</div>${boss?`<h2 style="margin:12px 0 0">${esc(bn)}</h2><div class="b"><i style="width:${b.lebenspunkte/b.lebenspunkte_voll*100}%;background:linear-gradient(90deg,#7e1609,#f0562c)"></i></div><small>${esc(b.lebenspunkte)} von ${esc(b.lebenspunkte_voll)} Lebenspunkten</small><br>`:''}<small>${spruch}</small></div><svg viewBox="0 0 512 512" role="img" aria-label="Drache"><defs><linearGradient id="g" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#ffd08a"/><stop offset=".3" stop-color="#e0591f"/><stop offset=".7" stop-color="#7a200d"/><stop offset="1" stop-color="#1c0d08"/></linearGradient></defs>${DRACHE.replaceAll('currentColor','url(#g)')}</svg></div>
    ${l.length?`<div class="h">${l.map(s=>{const x=s.attributes,m=x.punkte_bis_aufstieg||1;return`<div class="k"><div class="r"><div><b class="n">${esc(x.held)}</b><small>${esc(x.klasse?x.titel+', '+x.klasse:x.titel)}</small></div><div class="st">${esc(s.state)}</div></div><div class="b"><i style="width:${Math.min(100,x.punkte/m*100)}%"></i></div><small>${x.schonzeit?'Hat Schonzeit':`Noch ${m-x.punkte} Punkte bis Stufe ${+s.state+1}`}<br>${esc(x.gold)} Gold, ${esc(x.erledigt)} Quests, ${x.serie===1?'1 Tag':esc(x.serie)+' Tage'} in Folge</small></div>`}).join('')}</div>`:''}
    <div class="u"><div class="k"><h2>Offen</h2>${q.length?`<ul>${q.slice(0,10).map(t=>`<li><span>${esc(t.name)}<small>${esc(t.bereich)}</small></span><span>+${esc(t.punkte)}</span></li>`).join('')}</ul>${q.length>10?`<small>und ${q.length-10} weitere</small>`:''}`:'<small>Nichts zu tun. Genieß es leise.</small>'}</div><div class="k"><h2>Zuletzt besiegt</h2>${z.length?`<ul>${z.map(t=>`<li><span>${esc(t.was)}<small>${esc(t.wer)}, ${zeit(t.wann)}</small></span><span>+${esc(t.punkte)}</span></li>`).join('')}</ul>`:'<small>Noch keine Heldentaten. Der Lappen ist trocken.</small>'}</div></div>${b?.kapitel?`<div class="k" style="margin:0 22px 22px"><h2>Heldensage: ${esc(b.kapitel)}</h2><div style="line-height:1.5">${esc(b.kapitel_text)}</div></div>`:''}</ha-card>`}
}
if(!customElements.get('zuhause-heldenhaus'))customElements.define('zuhause-heldenhaus',Karte);
window.customCards=window.customCards||[];window.customCards.push({type:'zuhause-heldenhaus',name:'Heldenhaus',description:'Helden, offene Quests und letzte Taten'});
})();
