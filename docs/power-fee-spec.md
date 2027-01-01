# **CLAUDE IMPLEMENTATION SPECIFICATION: Power Fee Feature (PilcQ/ha-sahkotaulu)**

Target Repository: [PilcQ/ha-sahkotaulu](https://github.com/PilcQ/ha-sahkotaulu)  
Target Environment: Home Assistant Custom Integration (Python async) \+ Lovelace Web Components (`custom:sahkotaulu-*`)  
Document Role: Technical specification for direct implementation via Claude / Claude Code. Adheres strictly to the designated system architecture, mathematical integration contracts, entity identifiers, JSON schemas, Finnish UI microcopy, and phased delivery.

# **0\. Mandatory Operating Rules & Constraints**

* Mandatory Phase 0 Audit: Execute a comprehensive inspection of `custom_components/sahkotaulu/` (`config_flow.py`, `const.py`, `strings.json`, `translations/`), coordinator lifecycles, entity registries, and frontend Lovelace card shadow DOM implementations. Construct an explicit `IMPLEMENTATION_PLAN.md` mapping all planned file creations and alterations prior to modifying production code.  
* Fuse Guard vs. Power Fee Guard Isolation: Maintain complete boundary separation. Do not alter instantaneous per-phase fuse current monitoring (`L1`, `L2`, `L3` amperes), neutral line fault protection, *"Mahtuuko vielä"* phase margin checks, or *Sähkökuitti* receipt calculation workflows. Fuse Guard monitors physical instantaneous current; Power Fee Guard integrates net connection clock-hour average energy (`kWh / 1 h = kW`) within `XX:00:00–XX:59:59` and manages billing-period ratchet memory.  
* Backward Compatibility Preservation: Guarantee clean loading across legacy `ConfigEntry` schemas. If power fee keys are omitted in `entry.data` or `entry.options`, supply default parameters: `power_fee_enabled = False` and `shadow_calculation_enabled = False`.  
* Localization Contract: All code structure and technical naming remain strictly token-efficient English, while all entity identifiers, Finnish Distribution System Operator (DSO) product names (*Aikasiirto*, *Yleissiirto teho*, *Tehokausisähkö*), and user-facing UI strings must be preserved verbatim in Finnish.

# **1\. Calculation Engine Rules & Mathematical Specification**

## **1.1 Clock-Hour Window & Energy Integration**

* Clock Alignment: Aligned to local Home Assistant time via `homeassistant.util.dt.now()` on clock-hour boundaries (`HH:00:00.000` to `HH:59:59.999`).  
* Solar Netting within Hour:  
  * Integrate net grid power when consumption and local PV production are configured:  
    `P_net_kw = P_consumption_kw - P_production_kw`  
  * Export credits import during the clock-hour; billable clock-hour average cannot be negative:  
    `raw_hour_avg_kw = max(0.0, accumulated_net_kwh)`  
* Time-Weighted Numerical Integration:  
  * Avoid stall states under steady power profiles by accumulating `delta_kwh = last_net_power_kw * (delta_seconds / 3600.0)` across three distinct triggers:  
    1. Inbound state update on monitored power sensors.  
    2. Periodic 30-second coordinator ticker.  
    3. Clock-hour boundary events: `async_track_utc_time_change(hass, ..., minute=0, second=0)`.  
  * If the power sensor enters an `unavailable` or `unknown` state, preserve `accumulated_net_kwh` without integrating erroneous inputs. Emit an operational warning if sensor outage exceeds 300 seconds.

## **1.2 Main Fuse Size Rule & Power Threshold**

* Extract `main_fuse_amps` from integration configuration (e.g., `25`, `35`, `50`, `63`, `80`).  
* Connections up to 3×63 A (`main_fuse_amps <= 63`): `effective_threshold_kw = user_override_threshold_kw` if defined, otherwise assign `preset.threshold_kw_up_to_63a` (`8.0 kW` under the Finnish 2029 Energy Authority benchmark model).  
* Connections exceeding 3×63 A (`main_fuse_amps > 63`): The standard 8.0 kW household threshold is non-applicable by statute. Assign `effective_threshold_kw = 0.0` unless explicitly overridden.

## **1.3 Night Weighting (night\_discount)**

* When `night_discount.enabled == True` (e.g., Helen Sähköverkko *Aikasiirto*, covering `22-07` with weight `0.8`):  
  * Active for clock hours starting between `22:00` and `06:00` local time (`22:00–23:00` through `06:00–07:00`).  
  * Persisted billable hourly power: `weighted_hour_kw = raw_hour_avg_kw * weight`.  
  * Standard daytime multiplier (`07:00–22:00`): `weight_now = 1.0`.

## **1.4 Aggregation Rules & Dynamic Ratchet Ceiling**

Prior billing peaks establish an active cost threshold. Repeating consumption up to that level incurs zero additional tariff expense. The dynamic ceiling is derived via three distinct aggregation models:l  
top\_1\_monthly:  
applicability: "National 2029 Model, Paneliankosken Voima, Kuopion Sähköverkko"  
billing\_peak\_kw: "max(weighted\_hour\_kw across current calendar month, default=0.0)"  
active\_billing\_ceiling\_kw: "max(effective\_threshold\_kw, billing\_peak\_kw)"  
billable\_kw: "max(0.0, billing\_peak\_kw \- effective\_threshold\_kw)"  
locked\_monthly\_fee\_eur: "round(billable\_kw \* unit\_price\_eur\_kw\_month, 2)"

top\_3\_monthly:  
applicability: "Helen Sähköverkko (Aikasiirto)"  
tracked\_array: "Sorted descending top 5 completed hours: \[h1, h2, h3, h4, h5\]"  
billing\_peak\_kw: "h3 (default 0.0 if completed hours \< 3)"  
buffer\_slots\_logic:  
peaks\_above\_threshold: "count(h for h in \[h1, h2, h3\] if h \> effective\_threshold\_kw)"  
when\_peaks\_gte\_2:  
action: "Any incoming hour above max(effective\_threshold\_kw, h3) establishes a higher \#3"  
active\_billing\_ceiling\_kw: "max(effective\_threshold\_kw, h3)"  
when\_peaks\_lt\_2:  
buffer\_slots\_remaining: "2 \- peaks\_above\_threshold"  
action: "Next single peak consumes buffer slot without raising h3"  
active\_billing\_ceiling\_kw: "max(effective\_threshold\_kw, h3)"

rolling\_12\_months\_max:  
applicability: "Lahti Energia Sähköverkko (Yleissiirto teho)"  
tracked\_scope: "Current month \+ previous 11 completed months (13-month storage retention)"  
billing\_peak\_kw: "max(weighted\_hour\_kw across 12-month window)"  
active\_billing\_ceiling\_kw: "max(effective\_threshold\_kw, billing\_peak\_kw)"  
peak\_card\_metadata:  
peak\_expires\_date: "First day of month when active rolling peak departs window"  
expires\_in\_days: "Days remaining until peak departure"  
next\_highest\_peak\_kw: "Secondary peak replacing active ceiling upon expiration"

````

### 1.5 Real Allowed Power in Current Hour (active_real_ceiling_kw)

Convert the weighted billing ceiling to real meter power for load automation and live UI comparison:

* Active multiplier: `current_weight = night_discount.weight` if night window active, else `1.0`.
* Real ceiling conversion: `active_real_ceiling_kw = active_billing_ceiling_kw / current_weight`.
* Helen Reference: If `active_billing_ceiling_kw = 8.0 kW` during `22–07` (`weight = 0.8`), allowed real average power is `8.0 / 0.8 = 10.0 kW`.

## 2. Persistent State Management

Mid-hour restarts or host updates must preserve current hour metrics, monthly peaks, and historical rolling arrays. Utilize `homeassistant.helpers.storage.Store` targeted to `sahkotaulu_power_fee_{entry.entry_id}` with `STORAGE_VERSION = 1`.

```json
{
  "version": 1,
  "current_hour": {
    "hour_start_iso": "2027-01-12T18:00:00+02:00",
    "accumulated_net_kwh": 4.92,
    "last_sample_utc": "2027-01-12T16:36:00+00:00",
    "last_net_power_kw": 7.40
  },
  "current_month": {
    "month_key": "2027-01",
    "top_hours": [
      {
        "hour_start_iso": "2027-01-05T17:00:00+02:00",
        "raw_kw": 10.42,
        "weighted_kw": 10.42,
        "night_weighted": false
      }
    ]
  },
  "rolling_monthly_peaks": [
    {
      "month_key": "2026-02",
      "hour_start_iso": "2026-02-14T18:00:00+02:00",
      "raw_kw": 11.20,
      "weighted_kw": 11.20
    }
  ]
}
````

* Storage Throttling Policy: Prevent flash/SD degradation by avoiding disk writes per sample. Throttle normal integration via `store.async_delay_save(data_func, delay=120)`. Execute immediate writes via `await store.async_save(...)` upon:  
  * Clock-hour rollover (`XX:00:00`).  
  * Calendar month rollover.  
  * OptionsFlow submission.  
  * Home Assistant termination (`EVENT_HOMEASSISTANT_STOP`).  
  * Integration unload (`async_unload_entry`).  
* Recovery & Seeding:  
  * Compare stored `hour_start_iso` with current clock hour at startup. If identical, resume integration from `accumulated_net_kwh`. If historical, finalize past hour into history and initialize current hour at `0.0`.  
  * Expose service `sahkotaulu.reset_power_fee_peaks` with parameters for `kW` baseline and target `month_key` for retrofitting mid-winter installations.

# **3\. DSO Presets & Configuration Flow**

## **3.1 DSO Presets Schema (dso\_presets.json)**

Decouple DSO rate structures from integration logic into `custom_components/sahkotaulu/dso_presets.json`.

```
{
  "helen_aikasiirto": {
    "company": "Helen Sähköverkko",
    "product": "Aikasiirto",
    "power_fee_enabled": true,
    "unit_price_eur_kw_month": 1.97,
    "threshold_kw_up_to_63a": 0.0,
    "aggregation_rule": "top_3_monthly",
    "night_discount": { "enabled": true, "hours": "22-07", "weight": 0.8 },
    "alternative_product_id": "helen_yleissiirto"
  },
  "helen_yleissiirto": {
    "company": "Helen Sähköverkko",
    "product": "Yleissiirto",
    "power_fee_enabled": false,
    "unit_price_eur_kw_month": 0.0,
    "threshold_kw_up_to_63a": 8.0,
    "aggregation_rule": "top_1_monthly",
    "night_discount": { "enabled": false },
    "alternative_product_id": "helen_aikasiirto"
  },
  "lahti_yleissiirto_teho": {
    "company": "Lahti Energia Sähköverkko",
    "product": "Yleissiirto teho (2027)",
    "power_fee_enabled": true,
    "unit_price_eur_kw_month": 1.13,
    "threshold_kw_up_to_63a": 0.0,
    "aggregation_rule": "rolling_12_months_max",
    "night_discount": { "enabled": false },
    "alternative_product_id": "lahti_yleissiirto_2027"
  },
  "lahti_yleissiirto_2027": {
    "company": "Lahti Energia Sähköverkko",
    "product": "Yleissiirto (tehomaksuton, pientalot 2027)",
    "power_fee_enabled": false,
    "unit_price_eur_kw_month": 0.0,
    "threshold_kw_up_to_63a": 8.0,
    "aggregation_rule": "top_1_monthly",
    "night_discount": { "enabled": false },
    "alternative_product_id": "lahti_yleissiirto_teho"
  },
  "kuopio_aikasiirto": {
    "company": "Kuopion Sähköverkko",
    "product": "Aikasiirto",
    "power_fee_enabled": true,
    "unit_price_eur_kw_month": 1.32,
    "threshold_kw_up_to_63a": 0.0,
    "aggregation_rule": "top_1_monthly",
    "night_discount": { "enabled": false },
    "alternative_product_id": "kuopio_yleissiirto"
  },
  "kuopio_yleissiirto": {
    "company": "Kuopion Sähköverkko",
    "product": "Yleissiirto",
    "power_fee_enabled": false,
    "unit_price_eur_kw_month": 0.0,
    "threshold_kw_up_to_63a": 8.0,
    "aggregation_rule": "top_1_monthly",
    "night_discount": { "enabled": false },
    "alternative_product_id": "kuopio_aikasiirto"
  },
  "paneliankoski_tehokausi": {
    "company": "Paneliankosken Voima",
    "product": "Tehokausisähkö (2029-malli)",
    "power_fee_enabled": true,
    "unit_price_eur_kw_month": 3.00,
    "threshold_kw_up_to_63a": 8.0,
    "aggregation_rule": "top_1_monthly",
    "night_discount": { "enabled": false }
  }
}
```

Include fallback structures (`power_fee_enabled: false`, `threshold_kw_up_to_63a: 8.0` for 2029 shadow simulation) covering: Caruna, Caruna Espoo, Elenia, Vantaan Energia Sähköverkot, Tampereen Energia Sähköverkko, Turku Energia Sähköverkot, Kymenlaakson Sähköverkko, Vaasan Sähköverkko, and `custom` ("Muu verkkoyhtiö / Oma määritys").

## **3.2 Config Flow & Options Flow**

* Step 1 (DSO & Product Selection): Dynamic selection filtering `dso_company` and `dso_product` by `main_fuse_amps`. When `power_fee_enabled == False`, prompt with `shadow_power_fee_enabled` ("Simuloi tulevaa 8 kW tehomaksua taustalla") with a baseline unit price of 2.00 €/kW/kk. Optional input for `solar_production_power_entity`.  
* Step 2 (Preset Summary & Manual Override): Render preset summary metrics (`unit_price_eur_kw_month`, `threshold_kw`, `aggregation_rule`, `night_discount`). Support `override_preset_values: bool` to uncouple tariff changes from integration releases. If `alternative_product_id` is defined, permit delta overrides for base monthly fee (€/kk) and volumetric transmission fee (c/kWh) to ensure accurate comparative receipt analytics.

# **4\. Home Assistant Entities & Frontend Data Contract**

Expose the following 5 entities using the exact Finnish identifiers:

| Entity ID | Type & Classes | Formula & Boundary Rules |
| :---- | :---- | :---- |
| `sensor.sahkotaulu_aktiivinen_tehokatto` | `SensorEntityClass: POWERState: MEASUREMENTUnit: kW` | `round(active_real_ceiling_kw, 2)` where `active_real_ceiling_kw = max(effective_threshold_kw, billing_peak_kw) / current_weight`. Represents maximum allowed real average load for the active hour without raising tariff tier. |
| `sensor.sahkotaulu_tuntiennuste` | `SensorEntityClass: POWERState: MEASUREMENTUnit: kW` | `round(accumulated_net_kwh + (current_net_power_kw * remaining_seconds / 3600.0), 2)`. Projected 60-minute net average power if instantaneous load remains constant. |
| `sensor.sahkotaulu_vapaa_lopputunnin_teho` | `SensorEntityClass: POWERState: MEASUREMENTUnit: kW` | `max(0.0, (active_real_ceiling_kw - accumulated_net_kwh) / (remaining_seconds / 3600.0))`. **Zero-Division Guard:** When `remaining_seconds < 30`, clamp denominator to `30 / 3600.0` or freeze state to prevent division spikes. Direct input for 6–16 A EV modulation. |
| `sensor.sahkotaulu_kuukauden_tehomaksu` | `SensorEntityClass: MONETARYState: TOTALUnit: €` | Locked monthly power fee in EUR (incl. VAT). If `power_fee_enabled == False` with shadow mode active, entity state reports `0.00` while shadow cost is published in attributes. |
| `binary_sensor.sahkotaulu_tehomaksu_leikkaus` | `BinarySensorEntityState: on / off` | Evaluates `on` when **both** conditions are met:1) `elapsed_seconds >= 600` (10-minute suppression filter for brief kitchen loads)2) `tuntiennuste > aktiivinen_tehokatto`Applies a `0.15 kW` turn-off hysteresis to prevent rapid cycling. |

## **Frontend Data Contract (extra\_state\_attributes)**

To render visual components without WebSocket history queries, publish the following attribute payload on `sensor.sahkotaulu_tuntiennuste` and `sensor.sahkotaulu_kuukauden_tehomaksu`:

* Real-time Hour State: `hour_window_label` (e.g. `"18:00–19:00"`), `accumulated_kwh`, `forecast_real_kw`, `forecast_weighted_kw`, `elapsed_minutes`, `remaining_minutes`, `threshold_kw`, `active_billing_ceiling_kw`, `active_real_ceiling_kw`, `night_discount_active` (`bool`), `night_weight` (`float`), `status_level` (`"ok" | "warning" | "new_peak"`), `required_reduction_kw`, `forecast_extra_cost_eur`.  
* Billing Memory & Comparison State: `dso_company`, `dso_product`, `power_fee_enabled`, `shadow_mode`, `aggregation_rule`, `unit_price_eur_kw`, `billing_peak_kw`, `billable_kw`, `monthly_fee_eur`, `shadow_monthly_fee_eur`, `top_hours` (Top 5 list), `buffer_slots_remaining` (Helen), `rolling_peak_month`, `expires_in_days`, `next_highest_peak_kw` (Lahti), `alternative_product_name`, `alternative_product_diff_eur`.

# **5\. Lovelace Cards UI & Interaction Specification**

## **5.1 Main Panel (custom:sahkotaulu-card) – Hourly Budget Bar**

* Retain existing 3-phase gauges (`L1`, `L2`, `L3`) unchanged.  
* Render a horizontal Hourly Budget Bar (`Kuluva tasatunti klo HH:00–HH:00`) directly beneath phase monitors:  
  * Solid Fill: `accumulated_kwh` (committed floor for the hour).  
  * Translucent / Dashed Bar: `forecast_real_kw` (projected hourly total).  
  * Markers: Grey threshold marker (`threshold_kw` if `> 0`), highlighted active ceiling marker (`active_real_ceiling_kw`). Dynamic axis upper limit: `max(active_real_ceiling_kw * 1.25, forecast_real_kw * 1.1, 12.0)`.

| status\_level | Logic Trigger | Visual Style & Exact Finnish Microcopy |
| :---- | :---- | :---- |
| `ok` | `forecast_real_kw <= active_real_ceiling_kw` | Neutral Green: `Tuntikeskiarvo nyt {accumulated_kwh} kW -> ennuste {forecast_real_kw} kW (katto {active_real_ceiling_kw} kW)` |
| `warning` | `forecast_real_kw > active_real_ceiling_kw` AND `accumulated_kwh <= active_real_ceiling_kw` | Warning Yellow: `Ennuste {forecast_real_kw} kW (+{forecast_extra_cost_eur} €/kk) · Vähennä {required_reduction_kw} kW loppujen {remaining_minutes} min ajaksi` |
| `new_peak` | `accumulated_kwh > active_real_ceiling_kw` | Alert Red / Orange: `Uusi kuukausihuippu kertyy: {accumulated_kwh} kW (+{locked_extra_cost_eur} €/kk aiempaan)` |
| Night Badge | `night_discount_active == true` | Header Pill Badge: `Yöpaino -20 % · Todellinen {forecast_real_kw} kW lasketaan {forecast_weighted_kw} kW teholla` |

### **Responsive Card Configuration Modes**

```
type: custom:sahkotaulu-card
show_power_fee_bar: auto # Options: auto | always | compact | none
```

* `auto`: Automatically displayed when `power_fee_enabled` or `shadow_mode` is active; hidden otherwise.  
* `always`: Renders standard budget bar unconditionally; click action opens entity more-info dialog.  
* `compact`: Wall tablet / E-ink layout. Displays single status line `Tunti: {forecast_real_kw} / {active_real_ceiling_kw} kW` during `ok` state; auto-expands into warning/reduction microcopy on thresholds.  
* `none`: Completely suppresses the power fee bar.

## **5.2 "Mahtuuko vielä" / Device Section (Dual Phase \+ Power Fee Check)**

For every appliance configured (`name`, `power_kw`, `phases`), evaluate physical phase-fuse capacity along with projected hourly impact:  
`projected_with_device_kw = forecast_real_kw + (device_power_kw * (remaining_minutes / 60.0))`

* Red (`Ei mahdu · {phase} täyttyy`): Phase fuse capacity exceeded (physical integrity takes absolute precedence).  
* Green (`Mahtuu · 0 €`): Phase fuse within limits AND (`projected_with_device_kw <= active_real_ceiling_kw` or power fee disabled).  
* Yellow (`Sulake OK · +{extra_eur} €/kk`): Phase fuse allows load, but connection exceeds active ceiling.  
  * Clock-Hour Split Recommendation: When `remaining_minutes <= 30` and delaying execution to the next hour avoids the tariff surcharge, render:  
    `"Sulake kestää · Käynnistä klo {next_hour}:00, niin vältät +{extra_eur} €/kk tehomaksun."`

## **5.3 Peak Card (custom:sahkotaulu-peak-card)**

Adapts dynamically to the configured `aggregation_rule`:

1. `top_1_monthly` (National 8 kW Model / Paneliankoski / Kuopio):  
   * Peak value with timestamp: `Ti 12.1. klo 17–18: 10,4 kW`.  
   * Cost breakdown: `10,4 kW - 8,0 kW kynnys = 2,4 kW laskutettavaa -> 7,20 €/kk` (or `10,4 kW × 1,32 €/kW = 13,73 €/kk` if threshold is `0.0 kW`).  
   * Top 5 horizontal breakdown chart (`top_hours`).  
2. `top_3_monthly` (Helen – Top 3 Buffer Layout):  
   * Three primary metric containers: `#1 Suurin`, `#2 Toiseksi suurin`, and highlighted `#3 Laskutusteho`.  
   * Visual night indicator on weighted entries.  
   * Status alert caption: `"Puskuri täynnä: seuraava yli {h3} kW tunti nostaa laskutustehoa"`.  
3. `rolling_12_months_max` (Lahti – 12-Month Window):  
   * Peak display with origin timestamp and monthly invoice cost.  
   * Horizon indicator: `"Nykyinen laskutushuippu {billing_peak_kw} kW on ajalta {rolling_peak_month} — poistuu laskutuksesta {expires_in_days} päivän kuluttua, seuraavaksi korkein on {next_highest_peak_kw} kW."`

## **5.4 Receipt Card (custom:sahkotaulu-receipt-card)**

* Power Fee Transfer Line:  
  * Active tariff: `Tehomaksu ({billable_kw} kW × {unit_price} €/kW): {monthly_fee_eur} €` (or with threshold: `Tehomaksu ({billable_kw} kW yli {threshold_kw} kW kynnyksen × {unit_price} €/kW): {monthly_fee_eur} €`).  
  * Shadow simulation (`power_fee_enabled == false`, `shadow_mode == true`): Rendered in muted/italic styling and excluded from the billed sum: `Arvioitu 2029-tehomaksu nykykulutuksella: {shadow_monthly_fee_eur} €/kk`.  
* Comparative Transmission Section:  
  * Current contract cheaper (`diff > 0`): `"Vertailu: Yhtiösi {alternative_product_name}-tuotteella kuluvan kuukauden siirto olisi arviolta {diff} € kalliimpi."`  
  * Alternative contract cheaper (`diff < 0`): `"Vinkki: Yhtiösi {alternative_product_name}-tuote olisi kuluvan kuukauden kulutusprofiililla arviolta {abs_diff} € edullisempi."`

# **6\. Phased Implementation Order & Acceptance Criteria**

Execute across strictly gated phases. Each phase requires validation via tests and static typing checks prior to advancing.

## **Phase 1: Core Engine, Presets & Persistent State**

- [ ] Initialize `dso_presets.json` and create typing/deserialization classes in `custom_components/sahkotaulu/`.  
- [ ] Implement pure calculation module: clock-hour integration, solar subtraction, night weighting, and the three aggregation rules (`top_1_monthly`, `top_3_monthly`, `rolling_12_months_max`).  
- [ ] Implement `Store` handling: delayed saves, rollover triggers, unload saves, and `sahkotaulu.reset_power_fee_peaks` service.

## **Phase 2: Flow Handlers & Compatibility**

- [ ] Implement two-step ConfigFlow and OptionsFlow supporting DSO selection, fuse threshold checking, shadow toggles, and manual preset overrides.  
- [ ] Add backward compatibility migration ensuring existing installations without power fee keys load without validation errors.  
- [ ] Update `strings.json` and `translations/fi.json` with all Finnish UI microcopy.

## **Phase 3: Entities & Test Suite**

- [ ] Register all 5 Home Assistant entities with matching unique IDs and full `extra_state_attributes` payloads.  
- [ ] Establish test suite in `tests/test_power_fee.py` verifying the following 8 acceptance scenarios:  
  1. Short-Spike Filtering: 3-minute 14 kW spike at start of hour with 2 kW base load does not assert `binary_sensor.sahkotaulu_tehomaksu_leikkaus` and keeps `tuntiennuste <= 8.0 kW`.  
  2. Dynamic Ratchet Ceiling: Hour ending at 10.8 kW against an 8.0 kW threshold raises `aktiivinen_tehokatto` to 10.8 kW for subsequent intervals in that month.  
  3. Clock-Hour Split Strategy: An 8 kW load active from 18:30 to 19:30 with 3 kW base load splits evenly into 7.0 kW per hour, incurring 0.00 € fee under an 8.0 kW threshold.  
  4. Helen Top 3 & Night Multiplier: 10.0 kW load between 22:00–07:00 stores as 8.0 kW weighted power, adjusts `aktiivinen_tehokatto` by 1/0.8 at night, and locks fee to the 3rd highest peak.  
  5. Lahti 12-Month Peak Expiration: Peak older than 12 months expires on month rollover, correctly reducing billing power to `next_highest_peak_kw`.  
  6. Industrial Main Fuse Handling: Connection configured at 3×80 A removes default 8.0 kW household threshold (`threshold = 0.0 kW`).  
  7. Host Mid-Hour Reboot: Engine state restored at 18:42 from storage retains exact pre-restart `accumulated_net_kwh` and monthly peak history.  
  8. Boundary & Daylight Saving Safety: Transition dates across `Europe/Helsinki` run without integration errors, and `vapaa_lopputunnin_teho` clamps denominator at `XX:59:58` to avoid division by zero.

## **Phase 4: Frontend Web Components & Documentation**

- [ ] Implement Hourly Budget Bar, dynamic thresholds, and split-hour recommendation in `custom:sahkotaulu-card`.  
- [ ] Implement 3 DSO aggregation views in `custom:sahkotaulu-peak-card`.  
- [ ] Update `custom:sahkotaulu-receipt-card` with power fee breakdown, shadow tier, and tariff comparison banner.  
- [ ] Document configuration options, sensor definitions, and automations in `README.md`.

