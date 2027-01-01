# Power Fee Implementation Plan

**Status:** approved by Jukka on 1 January 2027 with the changes in section 2. All four phases are built. Each phase is its own pull request.

**Goal:** tell during the hour whether it will raise the power fee (tehomaksu), and show the fee on the cards and the receipt.

**Approach:** extend what exists. Version 1.3.1 already follows the clock hour (`hour.py`), forecasts it, keeps the month's highest hour, has an 8 kW limit and has a peak card. The new parts are the fee rules, storage, company products with a power fee, four entities and the card rows.

**Spec:** `docs/power-fee-spec.md`, copied unchanged from Jukka's attachment. Where the two differ, this plan wins once approved; every difference is in section 2.

**For agentic workers:** use superpowers:executing-plans, one phase at a time. Write each listed test first and see it fail.

## 1. Audit

Checked on `e2da453`: `ruff check .` is clean and all 443 tests pass. Finnish and English translations have the same 260 keys.

| Area | Now | Effect on this work |
| :-- | :-- | :-- |
| `hour.py` `HourTracker` | Integrates power between readings, splits at hour boundaries, holds a reading for 90 s at most, accepts a finished hour only if 95 % of it was measured | Extend; do not write a second engine |
| `coordinator.py` | Live readings, or polling every 9 to 30 s. Passes only bought power (`power_import`) to the tracker. Nothing of the hour is stored; Cozify refills it from its own history | A 30 s ticker already exists in effect. Signed power is available in `reading.power` |
| `sensor.py` | `hour_forecast` (W, attributes `limit`, `average_so_far`), `month_peak` (W, restored) | Overlap with `tuntiennuste` and the month's highest hour |
| `config_flow.py` | Setup asks only for the meter. Everything else is in the options menu. Options: `main_fuse`, `hour_limit`, `transfer_*`. All read with defaults | No new setup step and no entry migration are needed |
| `transfer_tariffs.py` | 17 companies with source link, first day and fees by fuse. Products with a power fee are left out on purpose | The natural home for the presets |
| `contracts.py`, `receipt.py` | Contract history by date; receipt for a day, week, month or year | The fee must follow the contract of its own month |
| `guard.py`, `models.free_current` | Fuse and neutral checks | Not touched |
| Cards (one JS file, shadow DOM) | `Board`, `Fit`, `Peak`, `Receipt` extend `Base`; entities are found by `translation_key`, not by entity id; texts for `fi` and `en` are in `TEXT` | New rows fit in; no new card type |
| `appliances.py` | `Store` named `sahkotaulu.<entry_id>` with a save throttle | Same pattern for the fee |
| Tests | No test runs the cards. `strings.json`, `services.yaml` and a type checker do not exist | See 2.15 and Phase 4 |

## 2. Where the plan differs from the spec

### Errors that would give wrong results

1. **Netting is per 15 minutes, not per hour.** Decree 767/2021 (chapter 4, sections 1 and 2) nets purchase and sale inside the 15-minute settlement period for sites up to 100 kVA, and that value must be used in billing. Plan: net each quarter, floor it at zero, add four quarters. The regulation does not mention netting in the power fee, so this is our reading.
2. **No `solar_production_power_entity`.** The main meter is at the grid connection, so its power is already consumption minus production. Subtracting production again would count it twice.
3. **The Helen "buffer" is wrong.** The third highest rises whenever a new hour is above it, unless #2 equals #3: with 10, 7 and 3 kW, a 9 kW hour moves it from 3 to 7. With Helen's threshold of 0 the spec's slot count is also always used up after three hours. Plan: drop `buffer_slots_remaining` and compute `fee with this hour - fee without it`. The card shows what the next hour would cost.
4. **The ceiling is useless early in the month without a threshold.** For Helen and Kuopio it starts at 0 kW, so the alarm would be on all the time. Plan: the alarm and the ceiling use `max(billing ceiling / weight, the user's own limit)`. The own limit is the existing `hour_limit`, 8 kW at first. Euros always come from the real fee, so a load under the own limit can still show its cost.
5. **`vapaa_lopputunnin_teho` is the allowed power of the whole home, not free power.** An EV charger fed with it would overshoot by the home's other use. Plan: keep the formula and add the attribute `change_kw` (allowed minus present power). The README uses it for EV charging.
6. **Acceptance test 1 contradicts the forecast formula.** During a 14 kW spike at the start of the hour the forecast is about 14 kW. Plan: the alarm stays off throughout, and the forecast is below 8 kW after the spike.
7. **Waiting for the next hour may not help.** Plan: recommend it only if `present power + appliance` for a whole hour fits under the next hour's ceiling, including its night weight and a change of month.
8. **Saving 120 s after each reading would never save.** Home Assistant pushes a delayed save further on every call, and readings come every 10 s. Plan: request a save at most every 120 s, as `appliances.py` does at its own pace.
9. **A partly measured hour is not a peak.** The spec would store it as such. Plan: keep the 95 % rule. Fill a gap from the meter's own kWh counters when they have at least 0.01 kWh precision, which also covers a restart.

### Better fit with this integration and Home Assistant

10. **Presets go to `transfer_tariffs.py`, not to `dso_presets.json`.** The JSON has no first day, source, base fee or c/kWh price, so the receipt and the comparison could not be calculated from it. One list also stays in the monthly price check.
11. **Four new entities; the existing hour forecast is extended.** A second forecast in kW beside *Tunnin ennuste* would confuse. It keeps its id, name and unit, so the current blueprint still works. In homes that sell electricity its value changes because of the netting.
12. **Entity ids are not forced.** Home Assistant forms them from the meter's name, and a fixed `sensor.sahkotaulu_*` would collide with two meters. The Finnish names stay as in the spec. The entities exist only when the fee or the simulation is on.
13. **Settings stay in the options menu,** not in the setup. Old entries load with defaults, without a version change.
14. **Starting data comes from Home Assistant's statistics,** marked as an estimate. Otherwise Lahti's 12-month fee would be too low for a year. The service remains for corrections.
15. **`strings.json` is not used in custom integrations.** Finnish and English change together in `translations/` and in the cards. A type checker would be a new dependency, so it is left out unless wanted.
16. **The comparison is calculated in the receipt command,** because it needs the month's hourly kWh. It is not a sensor attribute.
17. **Attributes are not repeated on two sensors.** Hour data is on the forecast, billing data on the fee. Fast-changing ones are kept out of the database.
18. **Section 0 forbids changing the receipt and "Mahtuuko vielä", but 5.2 and 5.4 require it.** Plan: only add to them. With the fee off, their output stays the same, and a test proves it for the receipt command.
19. **Wording:** `Tuntikeskiarvo nyt {accumulated_kwh} kW` shows kWh as kW. Plan: `Tunnissa kulunut {x} kWh, ennuste {y} kW (katto {z} kW)`. For Helen, `Uusi kuukausihuippu` becomes `Laskutusteho nousee`. For Lahti, the extra cost says that it lasts up to 12 months. `locked_extra_cost_eur` is missing from the spec's data contract and is added.

### Prices and rules, checked 1 January 2027

| Item | Result |
| :-- | :-- |
| National model | [Regulation of 2 February 2026](https://www.finlex.fi/api/media/authority-regulation/911686/mainPdf/main.pdf): highest 60-minute average of the month, minus 8 kW up to 3×63 A, no threshold above that, time-of-use division allowed. In force from **1 January 2029** |
| Helen Aikasiirto | [Confirmed](https://www.helensahkoverkko.fi/henkiloasiakkaat/tietoa-sahkonkulutuksesta/Verkkopalvelutuotteet-ja-hinnat): 1.97 €/kW, third highest hour, night 80 %, up to 80 A. Also 20.46 €/month, 2.96 / 1.56 c/kWh |
| Kuopio Aikasiirto | [Confirmed](https://www.kuopionenergia.fi/wp-content/uploads/2026/10/ke_sahkon_verkkopalveluhinnasto_a4_2026_261022.pdf): 1.32 €/kW, month's highest average power. Also 12.32 €/month, 2.27 / 1.36 c/kWh |
| Lahti Yleissiirto teho | [Confirmed](https://www.lahtienergia.fi/en/lahti-energia-sahkoverkko-en/electricity-network-prices/electricity-distribution-fees): 1.13 €/kW from 1 January 2027, highest hour of 12 months. Also 7.97 €/month, 3.11 c/kWh. **Missing from the spec:** night product with the same fee, 14.43 €/month, 3.60 / 1.48 c/kWh |
| Lahti without the fee | Confirmed: houses 20.08 to 39.78 €/month by fuse, 3.95 c/kWh. The product can be changed once in 12 months |
| Paneliankoski 3.00 €/kW over 8 kW | **Not confirmed.** Only from [a third party](https://tehomaksut.fi/verkkoyhtiot/); the company's page did not open. Not added before its own price list is read |
| 2.00 €/kW in the simulation | **An assumption,** not a published price. Shown as such and can be changed |
| Fixed clock hour | The regulation says "four adjacent 15-minute periods" and does not say whether they start on the hour. [Rakentaja.fi](https://rakentaja.fi/artikkelit/mita-sahkon-tehomaksu-tarkoittaa-nain-tulee-toimia/) says they do, citing the Energy Authority's guide, which did not open here. The hour stays aligned to the clock until the guide says otherwise |

The regulation bases the fee on the month's highest hour, so as we read it the third highest (Helen), the 12-month window (Lahti) and a zero threshold up to 63 A (also Kuopio) end by 2029. Every fee therefore has a first day, and a new row can follow.

## 3. Constraints for every phase

- The fuse, neutral and free-current calculations do not change.
- Without the new options the integration works as before, except the netting in homes that sell electricity.
- No new dependencies. Code and comments in English; Finnish product and entity names as in the spec.
- Company, product and contract history stay out of diagnostics.
- Prices can always be typed by hand. All prices include VAT.
- No release is made without Jukka's word.

## 4. Phases

### Phase 1: rules, hour and storage

**Create** `power_fee.py` (pure rules), `peaks.py` (storage and statistics), `services.yaml`, `tests/test_power_fee.py`, `tests/test_peaks.py`. **Change** `hour.py`, `coordinator.py`, `__init__.py`, `const.py`, `transfer_tariffs.py`, both translations (service texts), `tests/test_logic.py`, `tests/test_transfer_tariffs.py`.

```python
# power_fee.py
class Rule(StrEnum): TOP_1 = "top_1_monthly"; TOP_3 = "top_3_monthly"; ROLLING_12 = "rolling_12_months_max"
@dataclass(frozen=True, slots=True)
class PowerFee: price: float; threshold: float; rule: Rule; night_weight: float = 1.0
@dataclass(frozen=True, slots=True)
class Hour: start: int; kw: float; estimated: bool = False      # kw before the night weight
def weight(fee: PowerFee, start: int) -> float                  # night_weight for hours that start at 22 to 6 local time
def threshold(own: float | None, listed: float, fuse: float) -> float   # own, else 0 above 63 A, else listed
def billing_peak(fee: PowerFee, hours: Iterable[Hour], month: str) -> float
def monthly_fee(fee: PowerFee, hours: Iterable[Hour], month: str) -> float
def extra_cost(fee: PowerFee, hours: Iterable[Hour], new: Hour) -> float
def ceiling(fee: PowerFee, hours: Iterable[Hour], now: int, own_limit: float) -> float   # real kW

# peaks.py
class PeakBook:
    hours: list[Hour]
    async def async_load(self) -> None; async def async_save(self) -> None
    def add(self, hour: Hour) -> None; def reset(self, month: str, kw: float) -> None
```

- [x] **Netting.** `HourTracker.add(now, power, counters=None)` takes signed power and closes each quarter at zero or above. The forecast applies the same rule to the rest of the hour. Tests: +4 kW for 15 min, then -4 kW for 15 min, then 0 gives 1.0 kWh, not 0; within one quarter the same swing gives 0; the old tracker tests pass unchanged.
- [x] **Gaps.** Counters fill a break inside the hour. Tests: a 20 min break with fine counters completes the hour; with 1 kWh steps or a counter that went down the hour is not a peak; one warning after 300 s without power.
- [x] **Rules.** Tests: 10.8 kW with threshold 8 and 3.00 €/kW gives a ceiling of 10.8 and 8.40 €; hours 10, 7, 3 plus 9 move the third highest from 3 to 7; fewer than three hours give 0; 10 kW at night with weight 0.8 counts as 8, and a billing ceiling of 8 allows 10 at night; an 80 A fuse has threshold 0; a February 2026 peak counts in January 2027 and not in February.
- [x] **Storage.** `Store(hass, 1, f"sahkotaulu_power_fee_{entry_id}")` keeps the running hour and, for 25 months, the five highest day hours and five highest night hours of each month without the weight. So any rule, the simulation, a changed contract and last year's receipt use the same data. Save at most every 120 s, and at once on a new hour, unload and stop. Remove the file with the entry. Tests: a restart at 18:42 continues the hour; an hour that ended during a restart is counted only if it is complete; readings every 10 s for 10 min cause at most 5 writes.
- [x] **Statistics and service.** Fill missing months from hourly statistics once the recorder is ready. Register `sahkotaulu.reset_power_fee_peaks` (`config_entry_id`, `month_key`, `kw`) in `async_setup`. Tests: no recorder is not an error; measured hours are not replaced by estimates; a wrong month gives a translated error.
- [x] **Price list.** `Tariff` gets `power: PowerFee | None = None` and `PriceList` gets `power_products`. Add the confirmed Helen, Kuopio and Lahti products, and Lahti's products without the fee. First check whether `LE-Sähköverkko Oy` in `const.py` is today's Lahti Energia Sähköverkko. Tests: each row has a price, a rule and a source.

**Done when** all tests pass and a normal installation shows no change.

**As built:** the running hour is saved every 120 s only when the fee or the simulation is on; otherwise only when a stored hour changes, and at unload and stop. This spares memory cards. `LE-Sähköverkko Oy` is today's Lahti Energia Sähköverkko Oy (same business id 2075131-1), so the list has the new name.

### Phase 2: settings

**Change** `config_flow.py`, `const.py`, `contracts.py`, `price.py`, `diagnostics.py`, both translations, `tests/test_integration.py`, `tests/test_contracts.py`.

- [x] **Transfer page:** new choice *Tuotteessa on tehomaksu* (`power_fee_enabled`, off). When on, the company's products with a fee are offered; otherwise the next page asks price, threshold, rule and night weight. Following the list or typing own values uses the existing `transfer_listed` choice in place of `override_preset_values`.
- [x] **Simulation page** in the menu: *Simuloi tulevaa 8 kW tehomaksua taustalla* (`shadow_calculation_enabled`, off) and its price, 2.00 €/kW as a marked assumption. Hidden when the contract already has a fee.
- [x] **Comparison product:** the same company's product without or with the fee, from the list or typed.
- [x] **Contracts:** a contract stores its fee, and `compare()` notices a change of it, so the existing question about the day of the change works.

Tests: an entry with the options of 1.3.1 loads with the fee off; Helen and 25 A give 1.97, `top_3_monthly` and 0.8; Helen at 100 A offers no list price; typed values survive a new list price; 80 A with no typed threshold gives 0; removing the fee keeps the old months' fee in the history; diagnostics do not contain the company.

**As built:** an emptied threshold is saved as empty, and it means 8 kW, or 0 above 63 A. The comparison is its own menu row and is cleared when the company changes. An earlier contract that is added by hand is not asked about a power fee, so the receipt does not claim a change of it. The receipt card shows a changed power fee on its row of changes; the sum waits for Phase 4.

### Phase 3: entities

**Change** `sensor.py`, `binary_sensor.py`, `coordinator.py`, `icons.json`, both translations. **Create** `tests/test_power_fee_entities.py`.

| Key (Finnish name) | State |
| :-- | :-- |
| `hour_forecast` (Tunnin ennuste), exists | W as now, plus the spec's hour attributes |
| `power_ceiling` (Aktiivinen tehokatto) | kW, `ceiling()` |
| `power_rest_of_hour` (Vapaa lopputunnin teho) | kW, spec formula with at least 30 s in the divisor; attribute `change_kw` |
| `power_fee` (Kuukauden tehomaksu) | Home Assistant's currency, `TOTAL` with `last_reset` at the start of the month; 0.00 in the simulation; billing attributes |
| `power_fee_cut` (Tehomaksu leikkaus) | On after 600 s of the hour when the forecast is over the ceiling; off 0.15 kW below it and at a new hour |

- [x] The spec's eight acceptance scenarios as tests, with number 1 as in 2.6, number 4 with the fee of the third highest hour, and number 8 on 28 March and 31 October 2027.
- [x] Tests also for: no entities when both choices are off; no alarm on the first day of the month for Helen at 5 kW; an hour timer at xx:00:00 closes the hour without a new reading; a second meter gets its own entities.

**As built:** the state is worked out in a new file, `fee_watch.py`. `power_rest_of_hour` is never more than the main fuse lets through on three phases, because the formula alone allows hundreds of kilowatts in the last minutes. The alarm works in the simulation too. When the contract changes in the middle of a month, the sensor uses today's terms for the whole month; the receipt handles each contract in Phase 4. `monthly_fee_eur` is the state of the sensor and not an attribute.

### Phase 4: cards and README

**Change** `frontend/sahkotaulu-cards.js`, `receipt.py`, `tests/test_receipt.py`, `README.md`, `docs/`.

- [x] **Pictures first.** Draw the bar, the three peak views and the receipt with invented data, light and dark, phone and desktop. Jukka picks before any card code.
- [x] **`Board`:** hour bar under the phases, `show_power_fee_bar: auto | always | compact | none`, also in the card's settings form. `auto` shows it only when the fee or the simulation is on.
- [x] **`Fit`:** the fuse decides first. Then cost and, when 2.7 holds, the advice to wait.
- [x] **`Peak`:** a view for each rule. Without a fee the card stays as it is.
- [x] **`Receipt`:** the command returns each month's fee with its own contract, and the comparison. The fee joins the month's and year's sum; the simulation does not. Tests: the same answer as before when the fee is off; a contract that changes in the middle of a month; a year with months that have no data; an alternative that is cheaper and one that is dearer.
- [x] **Checks:** render every view with Playwright in Finnish and English, and check for console errors. Page jumps in WebKit were not tested: the drawing code that holds the height did not change.
- [x] **README:** settings, sensors, EV example with `change_kw`, limits of the estimate. Badges and the support section stay.
- [ ] **After merging:** add the power fee rows to the monthly price check and the change to the next release notes.

**As built:** Jukka picked the bar. The fees of past months are worked out in a new file, `fee_receipt.py`. Two contracts in one month share it by their days, each with its own hours; a new price of the same product keeps the hours of the whole month. The comparison is only for a month with one contract. The year shows the sum of the fees.

## 5. Review focus

- A network break over a change of hour: no false peak and no lost month.
- A change of contract in the middle of a month or a 12-month window: old months keep their own fee.
- A home that sells electricity: a sunny quarter must not hide an expensive one.
- The first hours of a month: no alarm for ordinary use.
- The clock change in October: the two hours from 3 to 4 stay separate.

## 6. Asked from Jukka

Approve section 2, above all items 1 to 5, 10 and 11. Then Phase 1 starts. Useful later, not needed now: a bill with a power fee from Helen, Kuopio or Lahti, to check the result against.
