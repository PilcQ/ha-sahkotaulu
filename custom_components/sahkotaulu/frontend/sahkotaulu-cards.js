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
      clock: "Milloin kannattaa?", peak: "Tuleeko kallis tunti?", receipt: "Päivän sähkökuitti", base: "Mitä talo syö yöllä?",
      clockD: "Vuorokauden kulutus, hinta ja halvin hetki kellotaululla", peakD: "Ennuste, ylittääkö tämä tunti tehorajan",
      receiptD: "Päivän sähkön hinta laitteittain", baseD: "Jatkuva pohjakuorma ja sen hinta vuodessa",
      cheapest: "halvin aika", tomorrow: "huomenna", now: "nyt", hour: "Klo {a}", used: "{a} kWh", hours: "Halvimman jakson pituus tunteina",
      clockNote: "Palkki on kulutus. Sisäkehä on hinta: mitä vahvempi väri, sitä kalliimpi.", clockNoPrice: "Palkki on kulutus. Hintaa ei ole.",
      stays: "Pysyy {a} kW:n rajan alla.", exceeds: "Ylittää {a} kW:n rajan. Siirrä jokin kuorma seuraavaan tuntiin.", limitMark: "raja {a} kW",
      peakNote: "Tumma osa on jo kulunut tänä tuntina. Haalea on ennuste, jos nykyinen teho jatkuu.", monthPeak: "Kuukauden korkein tunti", noPeak: "Ei vielä kokonaista tuntia",
      today: "Tänään", yesterday: "Eilen", total: "Yhteensä", rest: "Muu kulutus", noDay: "Tältä päivältä ei ole vielä tietoa.",
      partPrice: "Osalta päivää puuttuu hinta, joten summa on todellista pienempi.", ownPower: "Laitteet käyttivät myös omaa tuotantoa, joten niille ei lasketa hintaa.", noPrice: "Hintaa ei ole. Valitse hintasensori integraation asetuksista.",
      baseYear: "Vuodessa noin {a} kWh.", baseCost: "Vuodessa noin {a} kWh eli {b}. Jokainen 100 watin pudotus säästää noin {c}.", baseNote: "Palkki on yön pienin tuntiteho, {a} yötä. Luku on niiden mediaani.", baseWait: "Tarvitaan ainakin yksi mitattu yö.",
      loading: "Haetaan historiaa…", failed: "Historiaa ei saatu haettua.",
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
      clock: "When is it cheap?", peak: "Is an expensive hour coming?", receipt: "Electricity receipt", base: "What runs at night?",
      clockD: "The day's use, price and cheapest time on a clock face", peakD: "Forecast whether this hour exceeds the power limit",
      receiptD: "The day's electricity cost by appliance", baseD: "Constant base load and its yearly cost",
      cheapest: "cheapest time", tomorrow: "tomorrow", now: "now", hour: "At {a}", used: "{a} kWh", hours: "Length of the cheapest period in hours",
      clockNote: "The bar is consumption. The inner ring is price: the stronger the colour, the more expensive.", clockNoPrice: "The bar is consumption. There is no price.",
      stays: "Stays under the {a} kW limit.", exceeds: "Exceeds the {a} kW limit. Move a load to the next hour.", limitMark: "limit {a} kW",
      peakNote: "The dark part is already used this hour. The pale part is the forecast if the present power goes on.", monthPeak: "Highest hour of the month", noPeak: "No full hour yet",
      today: "Today", yesterday: "Yesterday", total: "Total", rest: "Other use", noDay: "There is no data for this day yet.",
      partPrice: "The price is missing for part of the day, so the real sum is higher.", ownPower: "Appliances also used your own production, so no cost is shown for them.", noPrice: "There is no price. Choose a price sensor in the integration's options.",
      baseYear: "About {a} kWh a year.", baseCost: "About {a} kWh or {b} a year. Every 100 watts less saves about {c}.", baseNote: "Each bar is the lowest hourly power of a night, {a} nights. The figure is their median.", baseWait: "At least one measured night is needed.",
      loading: "Loading history…", failed: "Could not load the history.",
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
    .big{font-size:30px;font-weight:600;line-height:1.15;font-variant-numeric:tabular-nums}
    .bar{height:22px;background:var(--soft);border-radius:4px;position:relative;margin:16px 0 34px}.bar i{position:absolute;inset:0 auto 0 0;border-radius:4px;background:var(--l1)}.bar i+i{opacity:.38}.bar u{position:absolute;top:-5px;bottom:-5px;width:2px;background:var(--primary-text-color)}.bar u span{position:absolute;top:35px;right:0;transform:translateX(50%);white-space:nowrap;font-size:13px;color:var(--secondary-text-color)}
    .tabs{display:flex;gap:8px;margin-bottom:8px}.tabs button{min-height:40px;padding:0 14px;border-radius:20px;background:var(--soft)}.tabs [aria-pressed=true]{background:var(--primary-text-color);color:var(--card-background-color,#fff)}
    .head{margin:0 0 8px;min-height:2.8em}.head b{font-size:20px;font-weight:600}.sum{font-weight:600;border-top:2px solid var(--primary-text-color)}.dial{max-width:340px;margin:0 auto}.dial [data-h]{cursor:pointer;outline:0}.dial [data-h]:focus-visible .hit{stroke:var(--primary-color);stroke-width:2}
    .nights{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:3px;height:72px;align-items:end;margin-top:14px}.nights i{background:var(--l1);border-radius:3px 3px 0 0;min-height:2px;opacity:.6}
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
        const act = ev.target.closest?.("[data-h]");
        if (act) return this.act(act.dataset.h);
        const id = ev.target.closest?.("[data-e]")?.dataset.e;
        if (id) this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: id }, bubbles: true, composed: true }));
      });
    }
    act() {}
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
      const ids = this.watch();
      const seen = [Math.floor(Date.now() / 300000), device, hass.locale, hass.themes?.darkMode, ...ids, ...ids.map((id) => hass.states[id])];
      if (this._seen?.length === seen.length && seen.every((v, i) => v === this._seen[i])) return;
      this._seen = seen;
      this.classList.toggle("dark", !!hass.themes?.darkMode);
      this.paint();
    }
    get hass() { return this._hass; }
    extra() { return []; }
    watch() { return [...Object.values(this.e), ...this.extra()]; }
    t(key, v = {}) { return TEXT[lang(this._hass)][key].replace(/\{(\w)\}/g, (_, k) => v[k]); }
    tag() {
      const l = this._hass.locale || {};
      const by = { comma_decimal: "en-US", decimal_comma: "de", space_comma: "fr", quote_decimal: "de-CH", system: undefined };
      return l.number_format in by ? by[l.number_format] : l.language;
    }
    fmt(value, digits = 1) {
      return new Intl.NumberFormat(this.tag(), { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: this._hass.locale?.number_format !== "none" }).format(value);
    }
    currency() { return String(this._hass.states[this.e.price]?.attributes.unit_of_measurement || "EUR/").split("/")[0]; }
    money(value, digits = 2) {
      return new Intl.NumberFormat(this.tag(), { style: "currency", currency: this.currency(), minimumFractionDigits: digits, maximumFractionDigits: digits }).format(value);
    }
    perKwh(value) {
      const minor = { EUR: "c", SEK: "öre", NOK: "øre", DKK: "øre" }[this.currency()];
      return minor ? `${this.fmt(value * 100)} ${minor}/kWh` : `${this.fmt(value, 3)} ${this.currency()}/kWh`;
    }
    zone() { return this._hass.locale?.time_zone === "local" ? undefined : this._hass.config.time_zone; }
    local(ms) {
      this._dtf ??= {};
      const zone = this.zone();
      const f = (this._dtf[zone] ??= new Intl.DateTimeFormat("en-GB", { timeZone: zone, hourCycle: "h23", year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "numeric" }));
      return Object.fromEntries(f.formatToParts(ms).map((p) => [p.type, Number(p.value)]));
    }
    /** Midnight of the user's day, so many days from today. */
    midnight(days = 0) {
      const n = this.local(Date.now()), want = Date.UTC(n.year, n.month - 1, n.day + days);
      let ms = want;
      for (let i = 0; i < 2; i++) {
        const p = this.local(ms);
        ms += want - Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute);
      }
      return ms;
    }
    clockText(hour) {
      const l = this._hass.locale || {}, h12 = { 12: true, 24: false }[l.time_format];
      return new Intl.DateTimeFormat(l.time_format === "system" ? undefined : l.language, { hour: "numeric", minute: "2-digit", timeZone: "UTC", ...(h12 === undefined ? {} : { hour12: h12 }) }).format(Date.UTC(2026, 0, 1, hour % 24));
    }
    dateText(ms) {
      const p = this.local(ms), l = this._hass.locale || {}, two = (n) => String(n).padStart(2, "0");
      if (l.date_format === "DMY") return `${p.day}/${p.month}`;
      if (l.date_format === "MDY") return `${p.month}/${p.day}`;
      if (l.date_format === "YMD") return `${p.year}-${two(p.month)}-${two(p.day)}`;
      return new Intl.DateTimeFormat(l.date_format === "system" ? undefined : l.language, { day: "numeric", month: "numeric", timeZone: this.zone() }).format(ms);
    }
    /** Statistics, asked again every five minutes. Undefined while loading, null after an error. */
    stats(name, start, end, period, ids, types) {
      const key = JSON.stringify([start, end, period, ids]), age = Math.floor(Date.now() / 300000);
      this._stats ??= {};
      let slot = this._stats[name];
      if (slot?.key !== key) slot = this._stats[name] = { key };
      if (slot.age !== age) {
        slot.age = age;
        const done = (data) => {
          if (this._stats[name] !== slot) return;
          slot.data = data ?? slot.data ?? null;
          this.paint();
        };
        this._hass.callWS({
          type: "recorder/statistics_during_period", start_time: new Date(start).toISOString(), ...(end ? { end_time: new Date(end).toISOString() } : {}),
          period, statistic_ids: ids, types, units: { energy: "kWh", power: "W" },
        }).then(done, () => done(null));
      }
      return slot.data;
    }
    slots() { return this._hass.states[this.e.price]?.attributes.slots || []; }
    /** Bought energy and price of a day in five-minute steps, and the energy of other sensors. */
    day(offset, others = []) {
      const main = this.e.energy_import || this.e.power_import;
      const start = this.midnight(offset), end = offset < 0 ? this.midnight(offset + 1) : null;
      const data = this.stats("day", start, end, "5minute", [main, this.e.price, ...others].filter(Boolean), ["change", "mean"]);
      if (!data) return data;
      const prices = new Map((data[this.e.price] || []).map((r) => [r.start, r.mean])), slots = this.slots();
      const priceAt = (t) => {
        if (prices.has(t)) return prices.get(t);
        for (let i = slots.length - 1; i >= 0; i--) if (slots[i][0] <= t) return t < (slots[i + 1]?.[0] ?? slots[i][0] + 3600000) ? slots[i][1] : null;
        return null;
      };
      const rows = (id) => (data[id] || []).map((r) => ({ t: r.start, kwh: id === this.e.power_import ? r.mean / 12000 : Math.max(0, r.change || 0), price: priceAt(r.start) }));
      return { main: rows(main), others: Object.fromEntries(others.map((id) => [id, rows(id)])) };
    }
    waiting(data) { return `<p class="dim">${this.t(data === null ? "failed" : "loading")}</p>`; }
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

  const total = (rows) => {
    let kwh = 0, cost = 0, priced = 0;
    for (const r of rows) {
      kwh += r.kwh;
      if (r.price !== null && r.price !== undefined) { cost += r.kwh * r.price; priced += r.kwh; }
    }
    return { kwh, cost, priced };
  };

  class Clock extends Base {
    static key = "clock";
    static schema() { return [{ name: "hours", selector: { number: { min: 1, max: 12, mode: "box" } } }]; }
    getGridOptions() { return { columns: 6, min_columns: 6 }; }
    watch() { return [this.e.price].filter(Boolean); }
    act(hour) {
      this._pick = this._pick === hour ? null : hour;
      this.paint();
      this.shadowRoot.querySelector(`[data-h="${hour}"]`)?.focus({ preventScroll: true });
    }
    cheapest() {
      const byHour = new Map(), now = Date.now();
      for (const [t, p] of this.slots()) {
        const h = Math.floor(t / 3600000) * 3600000;
        if (h + 3600000 > now) byHour.set(h, [...(byHour.get(h) || []), p]);
      }
      const hours = [...byHour].sort((a, b) => a[0] - b[0]).map(([t, p]) => [t, p.reduce((a, b) => a + b) / p.length]);
      const n = Math.min(12, Math.max(1, Math.round(this._config.hours) || 3));
      if (hours.length <= n || hours.every((h) => h[1] === hours[0][1])) return null;
      let best = null;
      for (let i = 0; i + n <= hours.length; i++) {
        if (hours[i + n - 1][0] - hours[i][0] !== (n - 1) * 3600000) continue;
        const sum = hours.slice(i, i + n).reduce((a, h) => a + h[1], 0);
        if (!best || sum < best.sum) best = { sum, start: hours[i][0], n };
      }
      return best;
    }
    body() {
      const data = this.day(0);
      if (!data) return this.waiting(data);
      const hours = Array.from({ length: 24 }, () => ({ kwh: 0, seen: false, prices: [] })), now = this.local(Date.now());
      for (const r of data.main) {
        const h = hours[this.local(r.t).hour];
        h.kwh += r.kwh; h.seen = true;
        if (r.price !== null) h.prices.push(r.price);
      }
      const end = this.midnight(1);
      for (const [t, p] of this.slots()) {
        const h = hours[this.local(t).hour];
        if (t < end && (!h.seen || this.local(t).hour > now.hour)) h.prices.push(p);
      }
      for (const h of hours) h.price = h.prices.length ? h.prices.reduce((a, b) => a + b) / h.prices.length : null;
      const known = hours.map((h) => h.price).filter((p) => p !== null), low = Math.min(...known), high = Math.max(...known);
      const most = Math.max(0.1, ...hours.map((h) => h.kwh));
      const at = (r, h) => { const a = ((h / 24) * 360 - 90) * (Math.PI / 180); return `${(150 + r * Math.cos(a)).toFixed(2)} ${(150 + r * Math.sin(a)).toFixed(2)}`; };
      const arc = (r1, r2, a, b) => { const big = b - a > 12 ? 1 : 0; return `M${at(r1, a)}L${at(r2, a)}A${r2} ${r2} 0 ${big} 1 ${at(r2, b)}L${at(r1, b)}A${r1} ${r1} 0 ${big} 0 ${at(r1, a)}Z`; };
      const pick = this._pick === undefined || this._pick === null ? null : Number(this._pick), best = this.cheapest();
      const lines = (i) => [this.t("hour", { a: this.clockText(i) }), ...(hours[i].seen ? [this.t("used", { a: this.fmt(hours[i].kwh) })] : []), ...(hours[i].price !== null ? [this.perKwh(hours[i].price)] : [])];
      const dial = hours.map((h, i) => {
        const shade = h.price === null ? 0 : high > low ? 0.18 + 0.82 * ((h.price - low) / (high - low)) : 0.5;
        return `<g data-h="${i}" tabindex="0" role="button" aria-label="${esc(lines(i).join(", "))}"><path class="hit" d="${arc(34, 134, i, i + 1)}" fill="transparent"/>${h.price === null ? "" : `<path d="${arc(36, 52, i + 0.05, i + 0.95)}" style="fill:var(--l2)" fill-opacity="${shade.toFixed(2)}"/>`}${h.kwh > 0 ? `<path d="${arc(56, 56 + (76 * h.kwh) / most, i + 0.08, i + 0.92)}" style="fill:var(--l1)" fill-opacity="${pick === null || pick === i ? 1 : 0.4}"/>` : ""}</g>`;
      }).join("");
      let head = "", mark = "";
      if (pick !== null) head = `<b>${esc(lines(pick)[0])}</b><br>${esc(lines(pick).slice(1).join(", "))}`;
      else if (best) {
        const from = this.local(best.start).hour;
        mark = `<path d="${arc(26, 32, from, from + best.n)}" style="fill:var(--primary-text-color)"/>`;
        head = `<b>${esc(this.clockText(from))}–${esc(this.clockText(from + best.n))}</b><br>${this.t("cheapest")}${best.start >= end ? `, ${this.t("tomorrow")}` : ""}`;
      } else if (this.num(this.e.price) !== null) head = `<b>${esc(this.perKwh(this.num(this.e.price)))}</b><br>${this.t("now")}`;
      const hand = now.hour + now.minute / 60;
      const marks = [[0, 150, 13], [6, 288, 156], [12, 150, 298], [18, 12, 156]].map(([h, x, y]) => `<text class="d" x="${x}" y="${y}" text-anchor="middle" style="font-size:19px">${h}</text>`).join("");
      return `${head ? `<p class="head" aria-live="polite">${head}</p>` : ""}<svg class="dial" viewBox="0 0 300 300">${dial}${mark}<path d="M${at(34, hand)}L${at(134, hand)}" style="stroke:var(--primary-text-color);stroke-width:1.5;pointer-events:none"/>${marks}</svg><p class="dim">${this.t(known.length ? "clockNote" : "clockNoPrice")}</p>`;
    }
    after() {
      this.shadowRoot.querySelectorAll("[data-h]").forEach((g) => g.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); this.act(g.dataset.h); }
      }));
    }
  }

  class Peak extends Base {
    static key = "peak";
    getGridOptions() { return { columns: 6, min_columns: 6 }; }
    watch() { return [this.e.hour_forecast, this.e.month_peak].filter(Boolean); }
    body() {
      const f = this.num(this.e.hour_forecast), a = this._hass.states[this.e.hour_forecast]?.attributes || {}, limit = Number(a.limit);
      if (f === null || !(limit > 0)) return `<p>${this.t("noData")}</p>`;
      const peak = this.num(this.e.month_peak), when = Date.parse(this._hass.states[this.e.month_peak]?.attributes.hour_start), over = f > limit;
      const top = Math.max(limit * 1.25, f), used = ((a.average_so_far ?? f) * (Date.now() % 3600000)) / 3600000, w = (v) => Math.min(100, (v / top) * 100), lim = this.fmt(limit / 1000, limit % 1000 ? 1 : 0);
      const start = Number.isFinite(when) ? this.local(when).hour : 0;
      return `<button class="big ${over ? "bad" : ""}" data-e="${esc(this.e.hour_forecast)}">${this.fmt(f / 1000)} kW</button><p class="${over ? "bad" : ""}" style="margin-top:4px">${this.t(over ? "exceeds" : "stays", { a: lim })}</p><div class="bar"><i style="width:${w(Math.min(used, f))}%"></i><i style="width:${w(f)}%"></i><u style="left:${w(limit)}%"><span>${this.t("limitMark", { a: lim })}</span></u></div><button class="row" data-e="${esc(this.e.month_peak)}" style="border-top:1px solid var(--divider-color)"><span>${this.t("monthPeak")}${peak !== null && Number.isFinite(when) ? `<br><span class="dim">${esc(this.dateText(when))} ${esc(this.clockText(start))}–${esc(this.clockText(start + 1))}</span>` : ""}</span><span>${peak === null ? this.t("noPeak") : `${this.fmt(peak / 1000)} kW`}</span></button><p class="dim">${this.t("peakNote")}</p>`;
    }
  }

  class Receipt extends Base {
    static key = "receipt";
    static schema() { return [{ name: "entities", selector: { entity: { multiple: true, filter: { domain: "sensor", device_class: "energy" } } } }]; }
    getGridOptions() { return { columns: 6, min_columns: 6 }; }
    watch() { return []; }
    act(offset) { this._offset = Number(offset); this.paint(); }
    body() {
      const offset = this._offset || 0, ids = (this._config.entities || []).filter((id) => id !== this.e.energy_import);
      const tabs = `<div class="tabs">${[[0, "today"], [-1, "yesterday"]].map(([o, k]) => `<button data-h="${o}" aria-pressed="${o === offset}">${this.t(k)}</button>`).join("")}</div>`;
      const data = this.day(offset, ids);
      if (!data) return tabs + this.waiting(data);
      const all = total(data.main);
      if (!data.main.length) return `${tabs}<p class="dim">${this.t("noDay")}</p>`;
      const items = ids.map((id) => ({ n: this.nameOf(id), ...total(data.others[id]) })).filter((i) => i.kwh >= 0.005).sort((a, b) => b.kwh - a.kwh);
      const sum = items.reduce((a, i) => a + i.kwh, 0), own = sum > all.kwh * 1.02 + 0.05, hasPrice = all.priced > 0;
      if (items.length && !own && all.kwh - sum >= 0.005) items.push({ n: this.t("rest"), kwh: all.kwh - sum, cost: Math.max(0, all.cost - items.reduce((a, i) => a + i.cost, 0)) });
      const rows = items.map((i) => `<div class="row"><span>${esc(i.n)}<br><span class="dim">${this.fmt(i.kwh)} kWh</span></span><span>${hasPrice && !own ? this.money(i.cost) : ""}</span></div>`).join("");
      const note = !hasPrice ? "noPrice" : all.priced < all.kwh * 0.99 ? "partPrice" : own ? "ownPower" : ids.length ? "" : "pickLoads";
      return `${tabs}${rows}<div class="row sum"><span>${this.t("total")} ${this.fmt(all.kwh)} kWh</span><span>${hasPrice ? this.money(all.cost) : ""}</span></div>${note ? `<p class="dim">${this.t(note)}</p>` : ""}`;
    }
  }

  class BaseLoad extends Base {
    static key = "base";
    getGridOptions() { return { columns: 6, min_columns: 6 }; }
    watch() { return []; }
    body() {
      const data = this.stats("base", this.midnight(-13), null, "hour", [this.e.power_import, this.e.price].filter(Boolean), ["mean"]);
      if (!data) return this.waiting(data);
      const nights = new Map();
      for (const r of data[this.e.power_import] || []) {
        const p = this.local(r.start);
        if (p.hour >= 6 || r.mean === null) continue;
        const key = `${p.year}-${p.month}-${p.day}`, n = nights.get(key) || { t: r.start, all: [] };
        n.all.push(r.mean);
        nights.set(key, n);
      }
      const list = [...nights.values()].filter((n) => n.all.length >= 4).map((n) => ({ t: n.t, w: Math.min(...n.all) }));
      if (!list.length) return `<p class="dim">${this.t("baseWait")}</p>`;
      const sorted = list.map((n) => n.w).sort((a, b) => a - b), m = sorted.length >> 1, w = sorted.length % 2 ? sorted[m] : (sorted[m - 1] + sorted[m]) / 2;
      const prices = (data[this.e.price] || []).map((r) => r.mean).filter((p) => p !== null), price = prices.length ? prices.reduce((a, b) => a + b) / prices.length : this.num(this.e.price);
      const year = w * 8.76, top = Math.max(1, ...sorted);
      const text = price === null ? this.t("baseYear", { a: this.fmt(year, 0) }) : this.t("baseCost", { a: this.fmt(year, 0), b: this.money(year * price, 0), c: this.money(876 * price, 0) });
      return `<button class="big" data-e="${esc(this.e.power_import)}">${this.fmt(w, 0)} W</button><p style="margin-top:4px">${text}</p><div class="nights">${list.map((n) => `<i style="height:${(n.w / top) * 100}%" title="${esc(this.dateText(n.t))}: ${this.fmt(n.w, 0)} W"></i>`).join("")}</div><p class="dim">${this.t("baseNote", { a: list.length })}</p>`;
    }
  }

  window.customCards = window.customCards || [];
  for (const [tag, cls, key, trait] of [
    ["sahkotaulu-card", Board, "board", "power_import"],
    ["sahkotaulu-fit-card", Fit, "fit", "free_current"],
    ["sahkotaulu-flow-card", Flow, "flow", "power_import"],
    ["sahkotaulu-voltage-card", Volt, "volt", "voltage_l1"],
    ["sahkotaulu-clock-card", Clock, "clock", "power_import"],
    ["sahkotaulu-peak-card", Peak, "peak", "hour_forecast"],
    ["sahkotaulu-receipt-card", Receipt, "receipt", "power_import"],
    ["sahkotaulu-base-card", BaseLoad, "base", "power_import"],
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
