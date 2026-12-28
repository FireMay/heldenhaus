// Das besetzte Haus: Heldenhaus-Landkarte fürs Dashboard, nur zum Anschauen. Symbole: game-icons.net, CC BY 3.0
// Erzeugt von tools/baue_karte.py aus karte/heldenhaus-landkarte.src.js und der Karte der App.
(()=>{
const SYMBOLE=__SYMBOLE__;
__KARTE__
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
let S={bosses:[],own:[]};
const drei=()=>true,bossI=id=>S.bosses.find(b=>b.id===id)||S.own.find(b=>b.id===id),aus=(_,id)=>id&&{von:S.bosses.find(b=>b.season===id)?.ab||'01-01'};
__LAND__
const STIL=`:host{display:block}ha-card{display:block;overflow:hidden;background:radial-gradient(70% 60% at 50% 45%,#21403f,#10201f 72%,#0b1111)!important;border:1px solid rgba(255,214,138,.18)!important;border-radius:22px!important;color:#f5e4c3;container-type:inline-size}
.g{display:grid;grid-template-columns:minmax(0,560px) minmax(260px,1fr);gap:8px 28px;align-items:center;max-width:1080px;margin:auto;padding:20px 22px}h1,h2{font-family:Georgia,'Noto Serif',serif;margin:0;line-height:1.15}h1{font-size:28px;color:#ffd68a}h2{font-size:22px;color:#ffd68a}p{margin:6px 0 0;line-height:1.45;font-size:16px}.i{background:rgba(20,8,5,.6);border:1px solid rgba(255,214,138,.28);border-radius:16px;padding:16px 18px;margin-top:16px}.b{height:12px;border-radius:6px;background:#0b0706;margin:12px 0 6px;overflow:hidden}.b i{display:block;height:100%;background:linear-gradient(90deg,#7e1609,#f0562c)}.b.f i{background:linear-gradient(90deg,#6f8a3f,#c3c86a)}
.lk{display:block;width:100%;height:auto}.lk [data-land]{cursor:pointer;outline:0}.lk [data-land]:focus-visible .kg2,.lk .an .kg2{stroke:#fff;stroke-opacity:1;stroke-width:5;stroke-dasharray:none}.kn,.kr2{text-anchor:middle;paint-order:stroke;stroke:#140805;stroke-linejoin:round;pointer-events:none}.kn{font-family:Georgia,'Noto Serif',serif;font-weight:700;fill:#ffe2ad;stroke-width:6px}.kn.hell{fill:#fff6de}.kr2{font:600 19px Roboto,sans-serif;fill:#f3e2c2;stroke-width:5px}.zz text{font:700 24px Georgia,serif;fill:#ffe2ad;stroke:#140805;stroke-width:5px;paint-order:stroke}.zz text:nth-child(2){font-size:19px}.zz text:nth-child(3){font-size:15px}.ks{font:700 19px serif;text-anchor:middle;fill:#ffd35c;stroke:#140805;stroke-width:5px;paint-order:stroke;pointer-events:none}.kg{fill:none;stroke:#120a06;stroke-width:5;stroke-linejoin:round}.kg2{fill:none;stroke:#e3bd73;stroke-opacity:.75;stroke-width:1.8;stroke-dasharray:7 5}.brennt{fill:none;stroke-linejoin:round;pointer-events:none}
.wolke,.flamme{transform-box:fill-box;transform-origin:50% 50%}@keyframes z{50%{transform:translate(9px,-7px) scale(1.08);opacity:.65}}@keyframes f{50%{opacity:.55;transform:scale(1.12)}}@keyframes l{50%{opacity:.6}}
@media(prefers-reduced-motion:no-preference){.wolke{animation:z 9s ease-in-out infinite}.flamme{animation:f 1.6s ease-in-out infinite}.brennt{animation:l 2.2s ease-in-out infinite}}
@container (max-width:760px){.g{grid-template-columns:minmax(0,1fr);padding:16px 8px}.t{padding:0 10px}.t h1{font-size:24px}}`;
class Karte extends HTMLElement{
  setConfig(c){this._c=c||{}}
  getCardSize(){return 12}
  getGridOptions(){return{columns:'full',min_columns:6}}
  set hass(h){const o=h.states[this._c.entity]||h.states['sensor.heldenhaus_befreite_lander']||Object.values(h.states).find(s=>s.entity_id.startsWith('sensor.heldenhaus')&&s.attributes.bosse);
    const k=o?o.state+o.last_updated:'-';if(k===this._k)return;this._k=k;this._o=o;this.zeichne()}
  zeichne(){if(!this.shadowRoot){this.attachShadow({mode:'open'});const w=e=>{const l=e.target.closest?.('[data-land]');if(!l||(e.type==='keydown'&&e.key!=='Enter'&&e.key!==' '))return;e.preventDefault();this._w=this._w===l.dataset.land?null:l.dataset.land;this.zeichne();this.shadowRoot.querySelector(`[data-land="${CSS.escape(l.dataset.land)}"]`)?.focus({preventScroll:true})};this.shadowRoot.addEventListener('click',w);this.shadowRoot.addEventListener('keydown',w)}
    const a=this._o?.attributes;
    if(!a?.bosse){this.shadowRoot.innerHTML=`<style>${STIL}</style><ha-card><div class="g"><div class="t"><h1>Das besetzte Haus</h1><p>Die Karte ist gerade nicht lesbar. Heldenhaus antwortet nicht.</p></div></div></ha-card>`;return}
    S={rooms:a.zimmer||null,bosses:a.bosse,own:a.eigene||[],boss:a.kampf,bau:{builds:a.bauten||{},spoon:a.loeffel||{}}};
    const n=+this._o.state,g=HAUS().length,wahl=this._w||a.kampf?.id;
    this.shadowRoot.innerHTML=`<style>${STIL}</style><ha-card><div class="g"><div>${landkarte()}</div><div class="t"><h1>${n===g?'Das befreite Haus':'Das besetzte Haus'}</h1><p>${n===g?'Alle Länder sind frei. Für den Moment.':`${n} von ${g} Ländern befreit`}</p><div class="b f"><i style="width:${n/g*100}%"></i></div><div class="i" aria-live="polite">${this.info(wahl,a)}</div></div></div></ha-card>`;
    if(this._w)this.shadowRoot.querySelector(`[data-land="${CSS.escape(this._w)}"]`)?.classList.add('an')}
  info(id,a){const b=id&&bossI(id),l=landI(id)||inseln().find(x=>x.id===id);
    if(!l)return'<h2>Tipp ein Land an</h2><p>Dann siehst du, wer dort sitzt. Herausgefordert wird in der App unter „Team“.</p>';
    const z=landI(id)?lage(id):l.lage;if(z==='dunkel')return'<h2>Unerforscht</h2><p>„Was soll da sein? Da ist nichts, und da war auch noch nie etwas“, sagt Opa Feudel.</p>';
    const f=z==='frei'||z==='wolken',lohn=l.bereich?` Quests im Bereich ${esc(l.bereich)} bringen ${f?'jetzt':'nach der Befreiung'} 1 Gold extra.`:'',boss=`<b>${esc(b.name)}</b>`;
    const st=S.bau.builds[id],bau=(st&&l.b?`<p><b>${esc(l.b[0])}</b> <span style="color:#ffd35c">${'★'.repeat(st)}</span>, Stufe ${st}</p>`:'')+(S.bau.spoon.land===id?`<p>Hier liegt ein verirrter Teelöffel! Die nächste Quest im Bereich ${esc(l.bereich)} hebt ihn auf.</p>`:'');
    return `<h2>${esc(landI(id)?l.name:b.name)}</h2>${bau}`+({besetzt:`<p>${landI(id)?`${boss} hält dieses Land besetzt (${esc(l.raum)}).`:'Diese Insel ist noch besetzt.'}${lohn}</p>`,frei:`<p>${landI(id)?`Dieses Land ist befreit (${esc(l.raum)}). ${boss} ist besiegt.`:'Diese Insel ist befreit.'}${lohn}</p>`,wolken:`<p>Dieses Land gehört euch (${esc(l.raum)}). Aber dunkle Wolken ziehen auf: ${boss} würde es gern noch einmal versuchen.${lohn}</p>`,schlaf:`<p>${boss} schläft gerade (${esc(l.raum)}). Im ${wachAuf(id)} ist es mit der Ruhe vorbei.</p>`}[z]||`<p>${boss}: ${esc(a.kampf.spruch)}</p><div class="b"><i style="width:${a.kampf.hp/a.kampf.max*100}%"></i></div><p>Noch ${esc(a.kampf.hp)} von ${esc(a.kampf.max)} Lebenspunkten.${lohn}</p>`)}
}
if(!customElements.get('heldenhaus-landkarte'))customElements.define('heldenhaus-landkarte',Karte);
window.customCards=window.customCards||[];window.customCards.push({type:'heldenhaus-landkarte',name:'Heldenhaus: Landkarte',description:'Euer Haus als Landkarte mit besetzten und befreiten Ländern'});
})();
