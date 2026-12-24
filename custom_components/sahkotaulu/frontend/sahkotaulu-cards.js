/* Sähkötaulu: dashboard cards for any electricity meter. No outside libraries. */
{
  const TEXT = {
    fi: {
      board: "Sähkötaulu", fit: "Mahtuuko vielä?", flow: "Mihin sähkö menee?", volt: "Onko sähkö kunnossa?",
      boardD: "Vaiheet pääsulaketta vasten ja talon teho nyt", fitD: "Kertoo, mitkä laitteet voi vielä laittaa päälle",
      flowD: "Sähkön kulku verkosta ja paneeleista laitteisiin", voltD: "Vaiheiden jännitteet ja poikkeamat",
      buying: "Osto verkosta", selling: "Myynti verkkoon", fuse: "Pääsulake 3 × {a} A", noMeter: "Lisää ensin mittari: Asetukset, Laitteet ja palvelut, Sähkötaulu.",
      noPhases: "Tämä mittari ei anna vaihevirtoja.", noVolt: "Tämä mittari ei anna jännitteitä.", noData: "Mittarista ei saada juuri nyt tietoa.",
      tight: "Tiukin vaihe on {p}, ja sillä on vapaana {a} A.", over: "{p} ylittää pääsulakkeen {a} ampeerilla. Sammuta jokin sen kuormista.",
      fits: "Mahtuu", barely: "Mahtuu niukasti", no: "Ei, {p} yli {a} A", on: "Päällä", unknown: "Ei tietoa", pickLoads: "Lisää laitteet kortin asetuksissa.",
      grid: "Verkko", other: "Muu kulutus", sale: "Myynti", idle: "Ei kulutusta juuri nyt.",
      ok: "Kaikki vaiheet ovat sallitulla alueella.", out: "{p} on alueen 207–253 V ulkopuolella.",
      skew: "Vaiheiden jännitteet eroavat toisistaan {a} V. Jos ero jatkuu tai valot välkkyvät, ota yhteys sähköasentajaan.",
      device: "Mittari", title: "Otsikko", entities: "Ryhmät ja laitteet", loads: "Laitteet", name: "Nimi", power: "Teho", phases: "Vaiheet", entity: "Kytkin tai tehosensori", three: "Kolme vaihetta",
      sauna: "Kiuas", car: "Auton lataus", water: "Lämminvesivaraaja", oven: "Uuni",
    },
    en: {
      board: "Switchboard", fit: "Does it still fit?", flow: "Where does the power go?", volt: "Is the supply healthy?",
      boardD: "Phases against the main fuse and the home's power now", fitD: "Tells which appliances you can still switch on",
      flowD: "Power from the grid and panels to appliances", voltD: "Phase voltages and deviations",
      buying: "Buying from the grid", selling: "Selling to the grid", fuse: "Main fuse 3 × {a} A", noMeter: "Add a meter first: Settings, Devices & services, Sähkötaulu.",
      noPhases: "This meter gives no phase currents.", noVolt: "This meter gives no voltages.", noData: "The meter gives no data right now.",
      tight: "The tightest phase is {p}, with {a} A free.", over: "{p} is {a} A over the main fuse. Switch off one of its loads.",
      fits: "Fits", barely: "Barely fits", no: "No, {p} over by {a} A", on: "On", unknown: "No data", pickLoads: "Add appliances in the card settings.",
      grid: "Grid", other: "Other use", sale: "Sold", idle: "No consumption right now.",
      ok: "All phases are within the allowed range.", out: "{p} is outside the range 207–253 V.",
      skew: "The phase voltages differ by {a} V. If this goes on or lights flicker, contact an electrician.",
      device: "Meter", title: "Title", entities: "Circuits and appliances", loads: "Appliances", name: "Name", power: "Power", phases: "Phases", entity: "Switch or power sensor", three: "Three phases",
      sauna: "Sauna heater", car: "Car charging", water: "Water heater", oven: "Oven",
    },
  };
  const lang = (hass) => ((hass?.locale?.language || hass?.language || navigator.language || "en").startsWith("fi") ? "fi" : "en");
  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
  const PHASES = ["L1", "L2", "L3"];
  const DOMAIN = "sahkotaulu";
  const VOLT = 230;

  const CSS = `
    :host{--l1:#257de0;--l2:#f47230;--l3:#00b894;--sun:#f2a600;--bad:var(--error-color,#c42626);--soft:color-mix(in srgb,var(--primary-text-color) 9%,transparent)}
    :host(.dark){--l1:#338ced;--l2:#e76624;--l3:#00a888;--sun:#d28e05}
    ha-card{padding:16px;height:100%;box-sizing:border-box;color:var(--primary-text-color);display:flex;flex-direction:column;container-type:inline-size;overflow:hidden}
    h2{font-size:18px;font-weight:600;line-height:1.25;margin:0 0 12px}
    p{margin:12px 0 0;line-height:1.4}.dim{color:var(--secondary-text-color);font-size:14px}.bad{color:var(--bad);font-weight:600}
    button{font:inherit;color:inherit;background:none;border:0;padding:0;margin:0;text-align:inherit;cursor:pointer;min-width:0}
    button:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px;border-radius:6px}
    .top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:12px}
    .meter{background:#33332f;color:#f1f0ea;border-radius:8px;padding:12px;display:flex;flex-direction:column;justify-content:space-between;gap:12px;font-size:14px}
    .lcd{display:block;background:#c5cfae;color:#1b2114;border-radius:4px;padding:8px 10px;width:100%;box-sizing:border-box}
    .lcd b{display:block;font-size:clamp(20px,7.4cqw,38px);line-height:1.1;font-variant-numeric:tabular-nums;white-space:nowrap}
    .fuses{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;text-align:center;border:1px solid var(--divider-color);border-radius:8px;padding:10px;font-size:14px}
    .fuses button{text-align:center}.tube{display:block;height:92px;background:var(--soft);border-radius:5px;position:relative;overflow:hidden;margin:4px 0}
    .tube i{position:absolute;inset:auto 0 0;border-radius:4px 4px 0 0;transition:height .4s}.tube.over{outline:3px solid var(--bad)}
    .fuses b{font-size:16px;font-variant-numeric:tabular-nums;white-space:nowrap}
    .rail{display:grid;grid-template-columns:repeat(auto-fill,minmax(84px,1fr));gap:4px;background:#8f8d85;border-radius:6px;padding:6px;margin-top:12px}
    .rail button{background:#fbfaf6;color:#171715;border-radius:3px;padding:8px 4px;min-height:104px;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center;font-size:13px;line-height:1.2;overflow-wrap:anywhere}
    .sw{width:22px;height:38px;border-radius:4px;background:#cfcdc4;position:relative}.sw::after{content:"";position:absolute;left:3px;right:3px;height:17px;bottom:3px;background:#2b2b28;border-radius:3px}.sw.on::after{bottom:18px;background:#c42626}
    .row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px;padding:10px 0;border-top:1px solid var(--divider-color);width:100%;line-height:1.35}.row:first-of-type{border-top:0}.row span:last-child{text-align:right}
    .v{display:grid;grid-template-columns:24px minmax(0,1fr) auto;gap:10px;align-items:center;padding:9px 0;width:100%;font-variant-numeric:tabular-nums}
    .v>span:nth-child(2){height:10px;border-radius:5px;background:var(--soft);position:relative}.v i{position:absolute;width:12px;height:12px;border-radius:50%;top:-3px;margin-left:-9px;border:3px solid var(--card-background-color,#fff);transition:left .4s}
    svg{display:block;width:100%}svg text{fill:var(--primary-text-color);font-size:14px;font-family:inherit}svg .d{fill:var(--secondary-text-color)}
    @container (max-width:240px){.row{grid-template-columns:minmax(0,1fr);gap:2px;overflow-wrap:anywhere}.row span:last-child{text-align:left}}
    @container (max-width:360px){.top{grid-template-columns:minmax(0,1fr)}}
    @media(prefers-reduced-motion:reduce){*{transition:none!important}}`;

  /** The meter's entities by what they are, so renamed entities still work. */
  const entitiesOf = (hass, device) => {
    const map = {};
    for (const [id, e] of Object.entries(hass.entities || {}))
      if (e.platform === DOMAIN && e.device_id === device && e.translation_key) map[e.translation_key] = id;
    return map;
  };
  const mainMeter = (hass) =>
    Object.values(hass.entities || {}).find((e) => e.platform === DOMAIN && e.translation_key === "power_import")?.device_id;
  const ofKind = (hass, key) => Object.keys(hass.entities || {}).filter((id) => {
    const e = hass.entities[id];
    return e.platform === DOMAIN && e.translation_key === key;
  });

  class Base extends HTMLElement {
    static key = "";
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this.shadowRoot.addEventListener("click", (ev) => {
        const id = ev.target.closest?.("[data-e]")?.dataset.e;
        if (id) this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: id }, bubbles: true, composed: true }));
      });
    }
    static getStubConfig(hass) {
      const device = mainMeter(hass);
      return device ? { device } : {};
    }
    static schema() { return []; }
    static getConfigForm() {
      const t = (k) => TEXT[lang(document.querySelector("home-assistant")?.hass)][k];
      return {
        schema: [
          { name: "device", selector: { device: { integration: DOMAIN } } },
          { name: "title", selector: { text: {} } },
          ...this.schema(t),
        ],
        computeLabel: (s) => t(s.name),
      };
    }
    getCardSize() { return 4; }
    getGridOptions() { return { columns: 12, min_columns: 6 }; }
    setConfig(config) {
      if (!config || typeof config !== "object") throw new Error("Invalid configuration");
      this._config = config;
      this._seen = null;
      if (this._hass) this.hass = this._hass;
    }
    set hass(hass) {
      this._hass = hass;
      if (!this._config) return;
      const device = this._config.device || mainMeter(hass);
      this.e = device ? entitiesOf(hass, device) : {};
      const ids = [...Object.values(this.e), ...this.extra()];
      const seen = [device, hass.locale, hass.themes?.darkMode, ...ids, ...ids.map((id) => hass.states[id])];
      if (this._seen?.length === seen.length && seen.every((v, i) => v === this._seen[i])) return;
      this._seen = seen;
      this.classList.toggle("dark", !!hass.themes?.darkMode);
      this.paint();
    }
    get hass() { return this._hass; }
    extra() { return []; }
    t(key, v = {}) { return TEXT[lang(this._hass)][key].replace(/\{(\w)\}/g, (_, k) => v[k]); }
    fmt(value, digits = 1) {
      const l = this._hass.locale || {};
      const by = { comma_decimal: "en-US", decimal_comma: "de", space_comma: "fr", quote_decimal: "de-CH", system: undefined };
      const tag = l.number_format in by ? by[l.number_format] : l.language;
      return new Intl.NumberFormat(tag, { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: l.number_format !== "none" }).format(value);
    }
    /** Number of an entity, or null. Power is always in watts. */
    num(id) {
      const s = id && this._hass.states[id];
      if (!s || s.state === "" || !Number.isFinite(Number(s.state))) return null;
      return Number(s.state) * ({ kW: 1000, MW: 1e6 }[s.attributes.unit_of_measurement] || 1);
    }
    nameOf(id) {
      const s = this._hass.states[id];
      return s?.attributes.friendly_name || id;
    }
    three(key) { return PHASES.map((_, n) => this.num(this.e[`${key}_l${n + 1}`])); }
    paint() {
      const title = this._config.title || this.t(this.constructor.key);
      let body;
      if (!Object.keys(this.e).length) body = `<p>${this.t("noMeter")}</p>`;
      else body = this.body();
      this.shadowRoot.innerHTML = `<style>${CSS}</style><ha-card><h2>${esc(title)}</h2>${body}</ha-card>`;
      this.after?.();
    }
    fuse() { return Number(this._hass.states[this.e.free_current]?.attributes.main_fuse) || null; }
    unavailable() { return this.num(this.e.power_import) === null; }
  }

  class Board extends Base {
    static key = "board";
    static schema() {
      return [{ name: "entities", selector: { entity: { multiple: true, filter: [{ domain: ["switch", "light", "climate"] }, { domain: "sensor", device_class: "power" }] } } }];
    }
    extra() { return this._config.entities || []; }
    body() {
      const bought = this.num(this.e.power_import), sold = this.num(this.e.power_export);
      if (bought === null) return `<p>${this.t("noData")}</p>`;
      const selling = sold > 0, fuse = this.fuse(), amps = this.three("current");
      const lcd = `<div class="meter"><button class="lcd" data-e="${esc(selling ? this.e.power_export : this.e.power_import)}"><b>${this.fmt((selling ? sold : bought) / 1000, 2)} kW</b>${this.t(selling ? "selling" : "buying")}</button>${fuse ? `<span>${this.t("fuse", { a: fuse })}</span>` : ""}</div>`;
      let fuses = "", note = "";
      if (fuse && this.e.current_l1) {
        fuses = `<div class="fuses">${amps.map((a, n) => `<button data-e="${esc(this.e[`current_l${n + 1}`])}">${PHASES[n]}<span class="tube ${Math.abs(a) > fuse ? "over" : ""}"><i style="height:${a === null ? 0 : Math.min(100, (Math.abs(a) / fuse) * 100)}%;background:var(--l${n + 1})"></i></span><b>${a === null ? "–" : `${this.fmt(Math.abs(a))} A`}</b></button>`).join("")}</div>`;
        const free = this.three("free_current");
        if (!free.includes(null)) {
          const n = free.indexOf(Math.min(...free));
          note = free[n] < 0
            ? `<p class="bad">${this.t("over", { p: PHASES[n], a: this.fmt(-free[n]) })}</p>`
            : `<p>${this.t("tight", { p: PHASES[n], a: this.fmt(free[n]) })}</p>`;
        }
      } else note = `<p class="dim">${this.t("noPhases")}</p>`;
      const rail = (this._config.entities || []).map((id) => {
        const s = this._hass.states[id], w = id.startsWith("sensor.") ? this.num(id) : null;
        const on = w !== null ? w > 10 : !!s && !["off", "unavailable", "unknown"].includes(s.state);
        const value = w !== null ? `${this.fmt(w / 1000, 2)} kW` : s ? this._hass.formatEntityState?.(s) ?? s.state : this.t("unknown");
        return `<button data-e="${esc(id)}"><span>${esc(this.nameOf(id))}</span><span class="sw ${on ? "on" : ""}"></span><span>${esc(value)}</span></button>`;
      }).join("");
      return `<div class="top">${lcd}${fuses}</div>${rail ? `<div class="rail">${rail}</div>` : ""}${note}`;
    }
  }

  class Fit extends Base {
    static key = "fit";
    static getStubConfig(hass) {
      const t = TEXT[lang(hass)];
      return { ...super.getStubConfig(hass), loads: [
        { name: t.sauna, power: 6000, phases: "3" }, { name: t.car, power: 3680, phases: "L1" }, { name: t.water, power: 3000, phases: "3" }] };
    }
    static schema(t) {
      return [{ name: "loads", selector: { object: { multiple: true, label_field: "name", fields: {
        name: { label: t("name"), required: true, selector: { text: {} } },
        power: { label: t("power"), required: true, selector: { number: { min: 1, max: 50000, mode: "box", unit_of_measurement: "W" } } },
        phases: { label: t("phases"), selector: { select: { options: [{ value: "3", label: t("three") }, ...PHASES] } } },
        entity: { label: t("entity"), selector: { entity: { filter: [{ domain: "switch" }, { domain: "sensor", device_class: "power" }] } } },
      } } } }];
    }
    extra() { return (this._config.loads || []).map((l) => l.entity).filter(Boolean); }
    getGridOptions() { return { columns: 6, min_columns: 6 }; }
    running(id) {
      const s = this._hass.states[id];
      return id.startsWith("sensor.") ? this.num(id) > 50 : s?.state === "on";
    }
    body() {
      if (!this.e.free_current) return `<p class="dim">${this.t("noPhases")}</p>`;
      const loads = this._config.loads || [], free = this.three("free_current");
      if (!loads.length) return `<p class="dim">${this.t("pickLoads")}</p>`;
      const rows = loads.map((l) => {
        const only = PHASES.indexOf(l.phases), used = only < 0 ? [0, 1, 2] : [only];
        const need = Number(l.power) / used.length / VOLT;
        let text, bad = false;
        if (l.entity && this.running(l.entity)) text = this.t("on");
        else if (!(need > 0) || used.some((n) => free[n] === null)) text = this.t("unknown");
        else {
          const worst = used.reduce((a, b) => (free[b] < free[a] ? b : a)), left = free[worst] - need;
          bad = left < 0;
          text = bad ? this.t("no", { p: PHASES[worst], a: this.fmt(-left) }) : this.t(left < 2 ? "barely" : "fits");
        }
        return `<div class="row"><span>${esc(l.name)} <span class="dim">${this.fmt(Number(l.power) / 1000 || 0)} kW</span></span><span class="${bad ? "bad" : ""}">${text}</span></div>`;
      });
      return `<div>${rows.join("")}</div>`;
    }
  }

  class Flow extends Base {
    static key = "flow";
    static schema() { return [{ name: "entities", selector: { entity: { multiple: true, filter: { domain: "sensor", device_class: "power" } } } }]; }
    extra() { return [...(this._config.entities || []), ...ofKind(this._hass, "power_production"), ...ofKind(this._hass, "power_consumption")]; }
    connectedCallback() {
      this._ro ??= new ResizeObserver(([r]) => {
        const w = Math.round(r.contentRect.width);
        if (w && w !== this._w) { this._w = w; if (this._config && this._hass) this.after(); }
      });
      this._ro.observe(this);
    }
    disconnectedCallback() { this._ro?.disconnect(); }
    device(id) { return this._hass.devices?.[this._hass.entities[id]?.device_id]; }
    label(id) { const d = this.device(id); return d ? d.name_by_user || d.name : this.nameOf(id); }
    body() { return this.unavailable() ? `<p>${this.t("noData")}</p>` : `<svg role="img" aria-label="${esc(this.t("flowD"))}"></svg><p class="dim" hidden>${this.t("idle")}</p>`; }
    after() {
      const svg = this.shadowRoot.querySelector("svg");
      if (!svg) return;
      const bought = this.num(this.e.power_import), sold = this.num(this.e.power_export) || 0;
      const src = [{ n: this.t("grid"), v: bought, c: "var(--l1)", id: this.e.power_import }];
      for (const id of ofKind(this._hass, "power_production")) src.push({ n: this.label(id), v: Math.max(0, this.num(id) || 0), c: "var(--sun)", id });
      const total = src.reduce((a, s) => a + s.v, 0);
      let left = Math.max(0, total - sold);
      const out = [];
      const loads = [...ofKind(this._hass, "power_consumption").map((id) => [id, this.label(id)]), ...(this._config.entities || []).map((id) => [id, this.nameOf(id)])];
      for (const [id, n, v] of loads.map(([id, n]) => [id, n, this.num(id) || 0]).sort((a, b) => b[2] - a[2])) {
        const part = Math.min(left, v); // meters are not read at the same moment
        if (part >= 5) out.push({ n, v: part, id });
        left -= part;
      }
      if (left >= 5) out.push({ n: this.t("other"), v: left });
      if (sold >= 5) out.push({ n: this.t("sale"), v: Math.min(sold, total), id: this.e.power_export });
      const shown = src.filter((s) => s.v >= 5), sum = out.reduce((a, o) => a + o.v, 0);
      svg.nextElementSibling.hidden = sum > 0;
      svg.style.display = sum > 0 ? "" : "none";
      if (!sum) return;
      const W = Math.max(240, svg.clientWidth || (this._w || 400) - 32), gap = 26, side = Math.min(96, W * 0.24), wide = Math.min(170, W * 0.38);
      const H = Math.max(150, out.length * 48), k = (H - gap * out.length) / sum, x0 = side, x1 = W - wide;
      const cut = (s, px) => { const n = Math.floor(px / 7.4); return s.length > n ? `${s.slice(0, n - 1)}…` : s; };
      const kw = (v) => `${this.fmt(v / 1000, 2)} kW`;
      let h = "", oy = gap / 2;
      for (const o of out) { o.y = oy; o.u = 0; oy += o.v * k + gap; }
      let sy = (H - sum * k - gap * (shown.length - 1)) / 2;
      for (const s of shown) {
        const size = s.v * k, mid = sy + size / 2;
        let y = sy, rest = s.v;
        for (const o of out) {
          const v = Math.min(rest, o.v - o.u);
          if (v <= 0.01) continue;
          const a = y + (v * k) / 2, b = o.y + (o.u + v / 2) * k, m = (x0 + x1) / 2;
          h += `<path d="M${x0 + 8} ${a}C${m} ${a} ${m} ${b} ${x1} ${b}" fill="none" stroke-opacity=".38" style="stroke:${s.c};stroke-width:${Math.max(1, v * k)}"/>`;
          y += v * k; rest -= v; o.u += v;
        }
        h += `<g data-e="${esc(s.id)}"><title>${esc(s.n)}: ${kw(s.v)}</title><rect x="${x0}" y="${sy}" width="8" height="${Math.max(2, size)}" rx="2" style="fill:${s.c}"/><text x="${x0 - 8}" y="${mid - 3}" text-anchor="end">${esc(cut(s.n, side - 8))}</text><text class="d" x="${x0 - 8}" y="${mid + 14}" text-anchor="end">${kw(s.v)}</text></g>`;
        sy += size + gap;
      }
      for (const o of out) {
        const mid = o.y + (o.v * k) / 2;
        h += `<g ${o.id ? `data-e="${esc(o.id)}"` : ""}><title>${esc(o.n)}: ${kw(o.v)}</title><rect x="${x1}" y="${o.y}" width="8" height="${Math.max(2, o.v * k)}" rx="2" style="fill:var(--primary-text-color)"/><text x="${x1 + 16}" y="${mid - 3}">${esc(cut(o.n, wide - 16))}</text><text class="d" x="${x1 + 16}" y="${mid + 14}">${kw(o.v)}</text></g>`;
      }
      svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
      svg.style.height = `${H}px`;
      svg.innerHTML = h;
    }
  }

  class Volt extends Base {
    static key = "volt";
    getGridOptions() { return { columns: 6, min_columns: 6 }; }
    body() {
      if (!this.e.voltage_l1 && !this.e.voltage_l2 && !this.e.voltage_l3) return `<p class="dim">${this.t("noVolt")}</p>`;
      const volts = this.three("voltage"), known = volts.filter((v) => v !== null);
      const rows = volts.map((v, n) => `<button class="v" data-e="${esc(this.e[`voltage_l${n + 1}`])}"><span>${PHASES[n]}</span><span>${v === null ? "" : `<i style="left:${Math.min(100, Math.max(0, ((v - 207) / 46) * 100))}%;background:var(--l${n + 1})"></i>`}</span><span>${v === null ? "–" : `${this.fmt(v)} V`}</span></button>`).join("");
      if (!known.length) return `${rows}<p>${this.t("noData")}</p>`;
      const out = PHASES.filter((_, n) => volts[n] !== null && (volts[n] < 207 || volts[n] > 253)), gap = Math.max(...known) - Math.min(...known);
      const notes = [];
      if (out.length) notes.push(this.t("out", { p: out.join(", ") }));
      if (gap > 15) notes.push(this.t("skew", { a: this.fmt(gap, 0) }));
      return `${rows}<p class="${notes.length ? "bad" : "dim"}">${notes.join(" ") || (known.length === 3 ? this.t("ok") : "")}</p>`;
    }
  }

  window.customCards = window.customCards || [];
  for (const [tag, cls, key, trait] of [
    ["sahkotaulu-card", Board, "board", "power_import"],
    ["sahkotaulu-fit-card", Fit, "fit", "free_current"],
    ["sahkotaulu-flow-card", Flow, "flow", "power_import"],
    ["sahkotaulu-voltage-card", Volt, "volt", "voltage_l1"],
  ]) {
    if (customElements.get(tag)) continue;
    customElements.define(tag, cls);
    // Read when the picker opens: the user's language is not known yet when this file loads
    const text = (k) => TEXT[lang(document.querySelector("home-assistant")?.hass)][k];
    window.customCards.push({
      type: tag, preview: true,
      get name() { return key === "board" ? text(key) : `Sähkötaulu: ${text(key)}`; },
      get description() { return text(`${key}D`); },
      documentationURL: "https://github.com/PilcQ/ha-sahkotaulu",
      getEntitySuggestion: (hass, id) => {
        const e = hass.entities?.[id];
        if (e?.platform !== DOMAIN || !entitiesOf(hass, e.device_id)[trait]) return null;
        return { config: { type: `custom:${tag}`, ...cls.getStubConfig(hass), device: e.device_id } };
      },
    });
  }
}
