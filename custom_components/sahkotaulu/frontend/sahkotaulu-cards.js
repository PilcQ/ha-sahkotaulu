/* Sähkötaulu: dashboard cards for any electricity meter. No outside libraries. */
(async () => {
  // Home Assistant replaces the list of elements when it starts. What was defined before that is lost, so wait for it
  if (document.querySelector("home-assistant")) await customElements.whenDefined("home-assistant");
  const TEXT = {
    fi: {
      costMore: "Kulutus maksoi {a} enemmän kuin {b}.", costLess: "Kulutus maksoi {a} vähemmän kuin {b}.", costSame: "Kulutus maksoi saman verran kuin {b}.", usedMore: "Sähköä kului {a} enemmän kuin {b}.", usedLess: "Sähköä kului {a} vähemmän kuin {b}.", usedSame: "Sähköä kului saman verran kuin {b}.", inMonth: "{m}ssa", inYear: "vuonna {m}", sameTime: "{b} samaan aikaan", v_day: "eilen", v_week: "viime viikolla", v_day_old: "edellisenä päivänä", v_week_old: "edellisellä viikolla", colder: "Ulkona oli {a}° kylmempää.", warmer: "Ulkona oli {a}° lämpimämpää.", wholeMonth: "Koko {m} on arviolta {a}.", billTempHow: "Kuitti kertoo, oliko ulkona kylmempää vai lämpimämpää kuin vertailujaksolla. Sensorilla pitää olla tilastot.",
      fromTo: "Klo {a}–{b}", nowBest: "Nyt", today2: "tänään", cheapHour: "halvin tunti", cheapHours: "halvin {n} tunnin jakso", bestThen: "{w} {d}, {a}.", bestNow: "{w} alkaa nyt, {a}.", insteadNow: "Nyt {a}.", savesLittle: "Ero nykyhetkeen on niin pieni, ettei ajankohdalla ole juuri väliä.", savesOne: "{n}: säästät noin {a}", savesHow: "Kun {a} kWh kuluu silloin eikä heti ({h} h)", savesAny: "10 kWh säästää noin {a}", savesThen: "Kun käytät sen silloin etkä heti", usedToday2: "Tänään kulunut", anyTime: "Milloin vain", samePrice: "Hinta on sama kaikkina tunteina.", noAhead: "Hintasensori ei kerro tulevia hintoja.", fewPrices: "Tulevia hintoja ei ole vielä tarpeeksi. Huomisen hinnat tulevat noin klo 14.", priceNow: "Hinta nyt", priceParts: "sähkö, siirto ja vero",
      now_: "Sähkö nyt", now_D: "Onko kaikki kunnossa, mitä sähkö maksaa ja mitä vielä mahtuu", path: "Sivu, joka avautuu napautuksesta", pathHow: "Jätä tyhjäksi, niin napautus avaa sensorin tiedot.", fine: "Kaikki kunnossa", noChecks: "Mittari on yhteydessä", checkFuse: "sulake", checkVolt: "jännitteet", checkHour: "tämä tunti", full: "{p} yli pääsulakkeen", fullHow: "{a} A, pääsulake {b} A. Vähennä kuormaa tällä vaiheella.", onPhase: "Arvion mukaan vaihetta kuormittaa nyt {n}.", tight: "{p} on lähellä rajaa", tightHow: "{a} A, pääsulake {b} A.", voltOut: "Jännite poikkeaa", hourOver: "Tunti ylittämässä katon", hourOverHow: "Ennuste {a} kW, katto {b} kW.", noReading: "Mittariin ei ole yhteyttä", tNow: "Nyt", tSell: "Myyt nyt", tToday: "Tänään", tRoom: "Mahtuu vielä", tCheap: "Halvinta", tPrice: "Hinta nyt", tHour: "Tämä tunti", roomHow: "vaiheelle {p}, {a} A", noRoom: "Ei mahdu", sameAll: "sama koko ajan", estimateHour: "ennuste", newOne: "Uusi laite löytyi, {a}", newAsk: "Mikä se on? Vastaa Laitteet-kortissa.",
      viewNow: "Nyt", viewApp: "Laitteet", viewMoney: "Hinta", viewUse: "Kulutus", dashD: "Valmis näkymä: yhteenveto, laitteet, hinta ja kulutus",
      show_power_fee_bar: "Kuluvan tunnin palkki", barHow: "Näyttää tunnin kulutuksen tehokattoa vasten", bar_auto: "Kun tehomaksu tai simulointi on päällä", bar_always: "Aina", bar_compact: "Yhtenä rivinä, kunnes katto uhkaa ylittyä", bar_none: "Ei koskaan",
      hourNow: "Kuluva tunti", atHour: "klo\u00a0{a}", simulation: "simulointi", ceilingMark: "katto {a}\u00a0kW", hourUsed: "Tunnissa kulunut {a}\u00a0kWh, ennuste {b}\u00a0kW.", feeRises: "Maksu nousee tällä {a}.", hourLine: "Tunti {a}\u00a0/\u00a0{b}\u00a0kW",
      willRise: "Ennuste {a}\u00a0kW, maksu nousisi {b}.", willCross: "Ennuste {a}\u00a0kW ylittää katon.", cutBy: "Vähennä {a}\u00a0kW seuraavan {m}\u00a0minuutin ajaksi.", crossed: "Katto ylittyi.", crossedBy: "Katto ylittyi, maksu nousee jo {a}.", crossing: "Nykyisellä kulutuksella nousu on {a}.", yearLong: "Nousu kestää enintään 12 kuukautta.", nightShare: "Yöllä {a}\u00a0kW laskutetaan {b}\u00a0kW:na",
      staysUnder: "Pysyy {a}\u00a0kW:n katon alla.", exceedsTop: "Tämä tunti on ylittämässä {a}\u00a0kW:n katon.", feeIn: "Tehomaksu, {a}", feeInSim: "Tehomaksu, {a}, simulointi", feeOver: "{a}\u00a0kW − {b}\u00a0kW:n kynnys = {c}\u00a0kW × {d}", feeAll: "{a}\u00a0kW × {b}", feeUnder: "Korkein tunti {a}\u00a0kW on alle {b}\u00a0kW:n kynnyksen.", feeNone: "Tältä kuulta ei ole vielä kokonaista tuntia.", feeFew: "Maksu alkaa kertyä kolmannesta kokonaisesta tunnista.",
      rule1: "Kuukauden korkein tunti ratkaisee.", rule1Over: "Kuukauden korkein tunti ratkaisee. Keltainen osa ylittää kynnyksen.", rule3: "Kolmanneksi korkein tunti ratkaisee.", rule12: "12 kuukauden korkein tunti ratkaisee.", nightPart: "Yöllä tehosta lasketaan {a}\u00a0%.", guessedHours: "Osa tunneista on arvioitu tilastoista.",
      top_1: "Suurin", top_2: "Toiseksi suurin", top_3: "Laskutetaan", metered: "mitattu {a}\u00a0kW", nextRaises: "Seuraava yli {a}\u00a0kW:n tunti nostaa maksua.", leaves12: "Huippu on ajalta {a} ja poistuu {c} eli {b}\u00a0päivän päästä. Sen jälkeen korkein on {d}\u00a0kW, eli {e}.",
      powerFee: "Teho\u00ADmaksu", months: "{a}\u00a0kk", cheaper: "Yhtiösi {n} olisi tässä kuussa arviolta {a} halvempi.", dearer: "Yhtiösi {n} olisi tässä kuussa arviolta {a} kalliimpi.", sameCost: "Yhtiösi {n} maksaisi tässä kuussa arviolta saman verran.", withPower: "{a}, jossa on tehomaksu", simMonth: "Simulointi, ei mukana summassa: vuoden 2029 tehomaksu olisi {a} ({b}\u00a0kW × oletettu hinta {c}).", simYear: "Simulointi, ei mukana summassa: vuoden 2029 tehomaksu olisi näiltä kuukausilta yhteensä {a}.",
      fromHour: "Klo {a} alkaen maksu ei nouse.", gridFee: "Siirron tehomaksu +{a}", feeNote: "Euromäärä on siirtoyhtiön tehomaksun nousu tässä kuussa. Se ei ole sähkön hintaa.", feeNoteSim: "Euromäärä on siirtoyhtiön simuloidun tehomaksun nousu tässä kuussa. Se ei ole sähkön hintaa.",
      board: "Sähkötaulu", fit: "Mahtuuko vielä?", gauges: "Näytä vaiheiden mittarit", gaugesHow: "Virta verrattuna pääsulakkeeseen", flow: "Mihin sähkö menee?", volt: "Onko sähkö kunnossa?",
      boardD: "Vaiheet pääsulaketta vasten ja talon teho nyt", fitD: "Kertoo, mitkä laitteet voi vielä laittaa päälle",
      flowD: "Sähkön kulku verkosta ja paneeleista laitteisiin", voltD: "Vaiheiden jännitteet ja poikkeamat",
      buying: "Osto verkosta", selling: "Myynti verkkoon", fuse: "Pääsulake 3 × {a} A", noMeter: "Lisää ensin mittari: Asetukset, Laitteet ja palvelut, Sähkötaulu.",
      noPhases: "Tämä mittari ei anna vaihevirtoja.", noVolt: "Tämä mittari ei anna jännitteitä.", noData: "Mittarista ei saada juuri nyt tietoa.",
      
      on: "Päällä", unknown: "Ei tietoa", pickLoads: "Lisää laitteet kortin asetuksissa.",
      grid: "Verkko", other: "Muu kulutus", sale: "Myynti", idle: "Ei kulutusta juuri nyt.",
      ok: "Kaikki vaiheet ovat sallitulla alueella.", out: "{p} on alueen 207–253 V ulkopuolella.",
      skew: "Vaiheiden jännitteet eroavat toisistaan {a} V. Jos valot kirkastuvat tai himmenevät itsestään, soita verkkoyhtiön vikapalveluun.",
      device: "Mittari", title: "Otsikko", entities: "Ryhmät ja laitteet", loads: "Laitteet", taught: "Näytä opetetut laitteet", name: "Nimi", power: "Teho", phases: "Vaiheet", entity: "Kytkin tai tehosensori", three: "Kolme vaihetta",
      appl: "Laitteet", applD: "Opeta sähköä käyttävät laitteet ja vastaa, kun uusi löytyy", noLearn: "Tämä mittari ei anna vaiheiden tehoja, joten laitteita ei voi tunnistaa.",
      nothing: "Laitteita ei vielä tunneta.", nothingHow: "Mittari näkee vain koko talon. Opeta ensin laite, joka kuluttaa paljon, esimerkiksi kiuas. Sähkötaulu kysyy myöhemmin kuormista, jotka toistuvat.", nothingShort: "Laitteita ei vielä tunneta. Opeta ne Laitteet-kortissa.",
      teach: "Opeta laite", which: "Mikä laite?", ownName: "Muu nimi", go: "Jatka", back: "Peruuta", offFirst: "Varmista, että laite on nyt pois päältä.", howBig: "Opetus huomaa laitteen, jonka teho on vähintään noin 300 W yhdellä vaiheella. Alle 500 W:n laite tunnistuu epävarmemmin.", smaller: "Pienempi laite tarvitsee oman mittarin, esimerkiksi mittaavan pistorasian.", turnOn: "{a}: käynnistä nyt", waitStep: "Sähkötaulu odottaa tehon hyppyä. Älä käynnistä muuta samaan aikaan.", noStep: "Hyppyä ei näkynyt", noStepWhy: "Laitteen teho on ehkä alle noin 300 W, tai se nousee hitaasti kuten invertterilämpöpumpulla. Silloin laite tarvitsee oman mittarin, esimerkiksi mittaavan pistorasian.",
      started: "{a} käynnistyi juuri. Vaiheet: {p}.", isThis: "Tämä on {a}", again: "Yritä uudelleen", mixes: "Tämä näyttää samalta kuin {a}, joten ne voivat sekoittua.", ownMeter: "Tällä laitteella on oma mittari", ownMeterNow: "Tehomittari Home Assistantissa, nyt {a}", ownMeterIdle: "Tehomittari Home Assistantissa", ownMeterRun: "Käynti, jonka kortti merkitsi nimelle {a}, näkyy samaan aikaan tässä mittarissa.", ownMeterNew: "Tuntemattoman laitteen käynti näkyy samaan aikaan tässä mittarissa.", cardSaid: "Kortti merkitsi: {a}", cardNew: "Kortti: tuntematon laite", meterSaid: "Mittari: {a}", linkHow: "Kun liität mittarin, {b} saa oman rivin eikä sen käyntejä enää merkitä nimelle {a}.", linkNewHow: "Kun liität mittarin, {b} saa oman rivin ja teho tulee mittarista.", linkSameHow: "Kun liität mittarin, laitteen {a} teho tulee siitä eikä arviona.", link: "Liitä {a}", linkMeter: "Liitä mittari", isKnown: "Mittaa laitetta {a}", notSame: "Ei ole sama laite", foundNew: "Uusi laite löytyi", strangerOn: "Tuntematon laite on päällä", strangerOff: "Tuntematon laite oli juuri päällä", ran: "Käynyt {n} kertaa, yleensä {d} kerrallaan. Vaiheet: {p}.", ranAt: "Käynyt {n} kertaa, yleensä noin kello {h} ja {d} kerrallaan. Vaiheet: {p}.", least: "ainakin {n}", what: "Mikä tämä on?", otherOne: "Muu laite", dunno: "En tiedä",
      about: "noin {a}", recognised: "tunnistettu", wasNot: "Ei ole päällä", swapTo: "Vaihda: {a}", rename: "Vaihda nimi", addNote: "Lisää muistiinpano", editNote: "Muokkaa muistiinpanoa", delNote: "Poista muistiinpano", noteFor: "Muistiinpano: {a}", noteHow: "Vapaa teksti, esimerkiksi mistä laite tai ryhmä koostuu.", forget: "Poista", forgetSure: "Poista varmasti", details: "Näytä historia", estimateShort: "Laitteiden luvut ovat arvioita.", limitNow: "Uusia laitteita ehdotetaan {a} W:sta alkaen", limitSet: "Muuta rajaa", estimate: "Tunnistetut luvut ovat arvioita. Vapaa virta lasketaan aina mittarista.", adminOnly: "Vain ylläpitäjä voi opettaa laitteita.", actFailed: "Muutos ei onnistunut. Yritä uudelleen.", phase: "Vaihe {p}", unnamed: "Tunnistamaton",
      pump: "Lämpöpumppu", nowTab: "Laitteet", pastTab: "Mitä on käynyt", prev: "Edellinen päivä", next: "Seuraava päivä", baseUse: "Pohjakulutus", baseAll: "noin {a} W koko ajan", knownUse: "Tunnetut", newUse: "Tuntemattomat", smallUse: "Muu kulutus", smallHow: "Pienet ja tasaiset kuormat, joita ei erota toisistaan, ja alle {a} W tuntemattomat.", times: "{n} kertaa", once: "1 kerran", nameIt: "Anna nimi", unknownIs: "Tuntematon {a}", briefOne: "Lisäksi yksi pieni tai lyhyt tuntematon.", briefs: "Lisäksi {n} pientä tai lyhyttä tuntematonta.", nothingRan: "Tältä päivältä ei ole muistissa käyntejä.", pastNote: "Tuntemattomat on eroteltu tehon ja vaiheiden mukaan. Kaksi samanlaista laitetta voi näkyä yhtenä. Käynnit muistetaan noin viikon.", still: "käy nyt", dropHow: "Kaikki sen käynnit poistuvat, myös muilta päiviltä. Kulutus siirtyy kohtaan Muu kulutus. Jos sama kuorma käy uudelleen, se alkaa kertyä alusta.",
      partsN: "{n} osaa", part: "Osa {n}", partOn: "päällä", partOff: "pois", firstPart: "{a}: kytke yksi osa päälle", firstPartHow: "Esimerkiksi yksi levy täydelle teholle. Älä käynnistä muuta samaan aikaan.", partFound: "Osa {n} löytyi", partOffNow: "Sammuta se ja odota, että kortti pyytää seuraavaa.", nextPart: "Kytke seuraava osa päälle", nextPartHow: "Kun kaikki osat on käyty läpi, paina Valmis. Voit nimetä osat sen jälkeen.", partKnown: "Tämä osa on jo tuttu", ready: "Valmis", breakIn: "Opetus on tauolla", breakHow: "Jatka, jos osia puuttuu vielä.", goOn: "Jatka opettamista",
      group: "Luo ryhmä", groupName: "Ryhmän nimi", lights: "Valaistus", media: "Viihdelaitteet", heat: "Lämmitys", farm: "Maatila", addPart: "Lisää osia", addTo: "Lisää osia: {a}", byMeter: "Opeta osat yksi kerrallaan", byMeterHow: "Kytke ne päälle vuorotellen. Sopii isoille kuormille, kuten lieden levyille. Sopii myös laitteelle, jolla on monta tehoa.", byEntity: "Valitse Home Assistantista", byEntityHow: "Mittaavat pistorasiat, valot ja kytkimet.", byMove: "Siirrä opetettu laite tähän", byMoveHow: "Laitteen omat sensorit ja historia poistuvat.", whichMove: "Mikä laite siirretään?",
      find: "Hae nimellä", pickParts: "Valitse osat", noneHere: "Sopivia valoja, kytkimiä tai tehosensoreita ei ole.", watts: "Teho yhtä valoa tai kytkintä kohti (W)", rate: "Muuta tehoa", rateFor: "Teho: {a}", rateHow: "Anna teho, jonka laite käyttää täysin päällä. Uusi teho lasketaan tästä eteenpäin, ja jo kertyneet kilowattitunnit säilyvät.", ratedOn: "päällä noin {a}", save: "Tallenna", wattsHow: "Kytkin ja valo eivät kerro tehoaan. Himmennys lasketaan arviona.", addN: "Lisää {n}", meas: "mitattu", isPart: "Onko tämä osa laitetta {a}?", yesPart: "Kyllä, {a}", orPart: "Tai osa laitteesta", sameAs: "Sama laite kuin", orNew: "Tai uusi laite",
      stove: "Liesi tai uuni", kettle: "Vedenkeitin", dish: "Astianpesukone", wash: "Pyykinpesukone", dryer: "Kuivausrumpu", min: "min", h: "h",
      running: "Käy", pausing: "Tauolla", usedToday: "tänään", roomOn: "vapaana, tiukin vaihe {p}", roomMax: "vapaana enintään, tiukin vaihe {p}", sells: "myy", resting: "Lepää", mute: "Jätä taustalle", mutedN: "Taustalla {n}", mutedHow: "Näitä ei näytetä laitteina. Kulutus on mukana päivän kohdassa Muu kulutus.", unmute: "Tunnista taas", mutedToo: "Mukana on myös taustalle jätettyjen laitteiden kulutus.", twinsMute: "Jos tiedolla ei ole väliä, avaa laite ja paina Jätä taustalle.", twins: "{a} voivat sekoittua", twinsWhy: "Mittari näkee vain tehon ja vaiheen, ei laitetta. Nämä näyttävät siitä samalta, joten kortti voi näyttää väärän nimen.", twinsHow: "Mittaava pistorasia voi auttaa: lisää laite plus-kuvakkeesta kohdasta Valitse Home Assistantista. Laitteet, joilla ei ole omaa mittausta, voivat silti sekoittua keskenään.", maybe: "Voi olla myös {a}", onePart: "yksi osa: {a}", changeIcon: "Vaihda kuvake", iconFor: "Kuvake: {a}", autoIcon: "Valitse nimen perusteella", noneOn: "Mikään opetettu laite ei ole nyt päällä.", stopped: "Sammui {a} sitten", lastRun: "Viimeksi {d} klo {t}", plus: "Lisää", plusWhat: "Mitä lisätään?", newHow: "Laite, joka kuluttaa paljon. Kytket sen päälle, kun kortti pyytää.", groupHow: "Monta osaa yhdellä rivillä, esimerkiksi lieden levyt tai kodin valot.", oneHow: "Laite, jolla on oma tehosensori, esimerkiksi mittaava pistorasia. Myös yksittäinen valo tai kytkin.", pickOne: "Valitse laite", noneOne: "Vapaita tehosensoreita, valoja tai kytkimiä ei ole.", oneName: "Nimi kortilla", oneWatts: "Teho täysin päällä (W)", oneMeas: "Teho tulee tästä sensorista. Laitetta ei tarvitse opettaa.", oneAdd: "Lisää laite", oneOther: "Valitse toinen", near: "lähellä rajaa", overWord: "yli rajan",
      overload: "Ylikuorma: {p} on ollut yli pääsulakkeen koon ainakin minuutin. Sammuta jokin sen kuormista.", brief: "{p} on hetken yli pääsulakkeen koon. Lyhyt ylitys on tavallinen, kun moottori käynnistyy.",
      sunStops: "Luku varautuu siihen, että oma tuotanto loppuu.", sunOver: "Jos oma tuotanto loppuu, {p} ylittää pääsulakkeen {a} ampeerilla.", hidden: "Oma tuotanto voi peittää kuormaa, eikä sen vaiheita tiedetä. Tilaa voi olla vähemmän.",
      pick: "Valitse laitteet, jotka haluat päälle yhtä aikaa, ja näe, mitä vaiheita ne kuormittavat.", fitsAll: "Mahtuu", fitsBarely: "Mahtuu niukasti", fitsNot: "Ei mahdu", fitsMaybe: "Mahtuu ehkä", leaves: "Tiukimmalle vaiheelle {p} jää {a} A.", exceedsBy: "{p} ylittyisi {a} ampeerilla.", fullNow: "Nyt on jo täyttä. {p} ylittyisi {a} ampeerilla.",
      paused: "Tauolla, tila varattu", groupFuse: "Laskussa on vain pääsulake. Laitteen oma ryhmäsulake voi rajoittaa aiemmin.", and: "ja",
      own: "Oma tuotanto", ownPart: "Oman tuotannon määrää ei mitata, joten osa kulutuksesta puuttuu kuvasta.",
      tryIt: "Kokeile hälytystä", tryLook: "Etsitään nollavika-automaatiota…", tryAsk: "Kokeillaanko hälytystä?", tryHow: "Kortti muuttuu punaiseksi ja puhelimiin lähtee kriittinen ilmoitus. Molemmissa lukee KOKEILU. Ilmoitus voi soida myös äänettömällä, enintään 3 kertaa.", tryTell: "Kerro ensin muille kotona.", tryGo: "Kokeile nyt", tryCard: "Kokeile vain korttia", tryEnd: "Lopeta kokeilu kortissa",
      tryNone: "Puhelimiin ei tule vielä hälytystä", tryNoneHow: "Nollavika-automaatiota ei löytynyt. Tuo valmis pohja ja valitse puhelimet.", tryOff: "Nollavika-automaatio on pois päältä", tryOffHow: "Puhelimiin ei tule hälytystä, ennen kuin otat automaation käyttöön.", tryOpen: "Avaa automaatio", tryOld: "Automaation pohja on vanha", tryOldHow: "Vanhaa pohjaa ei voi kokeilla kortista, koska ilmoitus voisi näyttää oikealta. Tuo pohja uudelleen ja valitse puhelimet.", tryImport: "Tuo pohja",
      trialMark: "KOKEILU", trialCard: "Tämä ei ole oikea varoitus. Älä soita vikapalveluun.", trialPhone: "Tarkista, että puhelin soi, ja kuittaa ilmoitus.", trialNoPhone: "Puhelimiin ei lähetetty ilmoitusta.", trialFailed: "Automaation käynnistys epäonnistui, joten puhelimiin ei ehkä tullut ilmoitusta.", trialSays: "Oikeassa varoituksessa lukee näin:",
      neutral: "Mahdollinen nollavika", neutralWhy: "Yhden vaiheen jännite on käynyt liian korkealla ja toisen liian matalalla. Tämä voi olla hengenvaarallista.", n1: "Älä koske metallikuorisiin sähkölaitteisiin, vesihanoihin, metalliseen tiskipöytään tai sähkökeskuksen metalliosiin. Niissä voi olla vaarallinen jännite.", n2: "Katkaise sähköt pääkytkimestä vain, jos pääset siihen koskematta metalliosiin. Käytä yhtä kättä ja kuivia nahka- tai kumikäsineitä, ja vältä kosteita tiloja. Jos et pääse, älä koske keskukseen.",
      n3: "Soita verkkoyhtiösi vikapalveluun", n4: "Jos katkaisit sähköt, pidä ne poissa, kunnes vika on korjattu ja verkkoyhtiö antaa luvan kytkeä ne.", n5: "Jos havaitset savua, tulta tai palon hajua, poistu tilasta ja soita 112.", neutralNote: "Tämä kortti ei korvaa mittarin tai verkkoyhtiön valvontaa.", phone: "Verkkoyhtiön vikapalvelun numero", phoneHow: "Jätä tyhjäksi, niin kortti näyttää numeron, joka on Sähkötaulun asetuksissa.",
      clock: "Milloin kannattaa?", peak: "Tuleeko kallis tunti?", receipt: "Sähkökuitti", base: "Mitä talo syö yöllä?",
      clockD: "Tulevien tuntien hinta, halvin aika ja säästö", peakD: "Ennuste, ylittääkö tämä tunti tehorajan",
      receiptD: "Päivän, viikon, kuukauden ja vuoden sähkön hinta laitteittain", baseD: "Jatkuva pohjakuorma ja sen hinta vuodessa",
      tomorrow: "huomenna", now: "nyt", hour: "Klo {a}", used: "{a} kWh", hours: "Halvimman jakson pituus tunteina",
      clockNoPrice: "Hintaa ei ole. Anna se Sähkötaulun asetuksissa.",
      stays: "Pysyy {a}\u00a0kW:n rajan alla.", exceeds: "Tämä tunti menee yli {a}\u00a0kW:n rajan.", moveLoad: "Siirrä jokin kuorma seuraavaan tuntiin", roomLeft: "Rajaan on {a}\u00a0kW.", nextHour: "Uusi tunti alkaa {m}\u00a0min päästä.", canWait: "Voisiko {n} odottaa {m}\u00a0min?", takesMost: "Se ottaa nyt eniten, {a}.", waitGives: "Ilman sitä tunti jäisi noin {a}\u00a0kW:iin.", waitOver: "Ilman sitä tunti olisi noin {a}\u00a0kW, silti yli rajan.", hours: "Tämän päivän tunnit", hoursTop: "Tämän päivän tunnit. Korkein {a}\u00a0kW, {b}.", limitMark: "raja {a}\u00a0kW",
      peakNote: "Haalea palkki on ennuste. Raja on vertailuluku, koska tehomaksua ei ole asetettu. Jos siirtolaskussasi on tehomaksu, lisää se asetuksissa.", monthPeak: "Kuukauden korkein tunti", noPeak: "Ei vielä kokonaista tuntia",
      readerPage: "Avaa lukijan oma sivu. Toimii vain kotiverkossa.",
      swing: "Miten teho vaihtelee?", swingD: "Vaiheet nyt, päivän teho ja viikon heilahtelu kilowatteina tai ampeereina", unit: "Yksikkö, jossa kortti avautuu", home: "Koko koti", busiest: "Kuormitetuin vaihe", isNow: "{a} nyt", week: "Viikko", mean: "keskiarvo", span: "pienin–suurin", usual: "tavallisesti", mainFuse: "pääsulake {a} A", peakAt: "{a} klo {b}", rangeOf: "{a}: pienin {b}, suurin {c}, keskiarvo {d}", noDayShort: "ei tietoa", lastHours: "Kolme viime tuntia",
      day: "Päivä", month: "Kuukausi", year: "Vuosi", before: "Edellinen", later: "Seuraava", highest: "Suurin: {a} {b}", usage: "Kulutus", soFar: "Yhteensä tähän asti", changes: "Näytä muutokset avattuna", changesHow: "Muuten lista sopimusten vaihtumisista on kiinni, ja sen saa auki napauttamalla.", changesN: "{n} muutosta", changesLast: "viimeisin {a}", c_elec_company: "Sähköyhtiö vaihtui", c_elec_contract: "Sähkösopimus vaihtui", c_elec_price: "Sähkön hinta muuttui", c_elec_margin: "Sähkön hinta muuttui", c_elec_month: "Sähkön kuukausimaksu muuttui", c_move_company: "Siirtoyhtiö vaihtui", c_move_contract: "Siirtosopimus vaihtui", c_move_fuse: "Pääsulake vaihtui", c_move_price: "Siirtohinta muuttui", c_move_low: "Siirtohinta muuttui", c_move_tax: "Sähkövero muuttui", c_move_month: "Siirron perusmaksu muuttui", c_move_power: "Tehomaksu muuttui", p_low: "Muu aika", p_margin: "Marginaali", p_tax: "Sähkövero", p_month: "Kuukausimaksu", p_power: "Tehomaksu", newTerms: "ehdot muuttuivat", perKw: "{a}/kW", k_spot: "Pörssihinta", k_fixed: "Kiinteä hinta", k_cozify: "Cozify HAN", k_sensor: "Hintasensori", weekFee: "Kuukausimaksut, noin {b} viikossa, eivät ole mukana.", since: "Laskettu {a} alkaen.", today: "Tänään", yesterday: "Eilen", total: "Yhteensä", rest: "Muu kulutus", noDay: "Tältä päivältä ei ole vielä tietoa.", noTime: "Tältä ajalta ei ole tietoa.",
      fromWhat: "Mistä summa tulee", prices: "Hinnan asetukset", change: "Muuta asetuksia", toPrices: "Muuta hintoja ja maksuja", toPage: "Avaa Sähkötaulun asetussivun", noTransfer: "Siirtohintaa ei ole annettu", oFrom: "Hinta haetaan", o_cozify: "Cozify HAN", o_cozify_spot: "Cozify HAN, pörssihinta", o_cozify_fixed: "Cozify HAN, kiinteä hinta", o_fixed: "Kiinteä hinta", o_sensor: "Hintasensori", o_spot_cozify: "Pörssihinta, Cozify HAN", o_spot_porssisahko: "Pörssihinta, porssisahko.net", o_spot_spot_hinta: "Pörssihinta, spot-hinta.fi", oBackup: "{a} (varalla)", sMargin: "Marginaali", k_general: "Yleissiirto", k_night: "Yösiirto", k_season: "Kausisiirto", sSeller: "Sähköyhtiö", sWho: "Siirtoyhtiö", sChecked: "Hinta tarkistettu {a}.", sOld: "Vertaa hintaa laskuusi.", sMonth: "Siirron perusmaksu", perMonth: "{a}/kk", sElec: "Sähkö", sMove: "Siirto", sTax: "Sähkö\u00ADvero", monthFees: "Kuukausimaksut", monthFee: "Noin {b} päivässä. Ei ole mukana päivän summassa, koska maksu on sama, vaikka sähköä ei kuluisi.", sFee: "Sähkön kuukausimaksu", sEnds: "Sopimus päättyy", ended: "päättynyt", sNext: "Uusi hinta {a} alkaen", newFrom: "{n} alkaa {a} {b}", newContract: "Uusi sähkösopimus", inDays: "{n} päivän päästä", o_spot: "Pörssihinta", moveShort: "Siirto on mukana siitä alkaen, kun se lisättiin asetuksiin.", partPrice: "Osalta päivää puuttuu hinta, joten summa on todellista pienempi.", ownPower: "Laitteet käyttivät myös omaa tuotantoa, joten niille ei lasketa hintaa.", noPrice: "Hintaa ei ole. Valitse integraation asetuksista, mistä sähkön hinta haetaan.",
      baseYear: "Vuodessa noin {a} kWh.", baseCost: "Vuodessa noin {a} kWh eli {b}. Jokainen 100 watin pudotus säästää noin {c}.", baseNote: "Palkki on yön kulutus kello {b}–{c}, {a} yötä. Iso luku on öiden matalimpien tuntitehojen mediaani.", nights: "Öiden määrä", nightsHow: "Montako yötä palkkeina näytetään, 2–14.", nightMost: "Eniten {a}", nightLeast: "Vähiten {a}", nightLast: "Viime yönä", nightHigh: "Korkein klo {a}–{b}", nightLow: "Matalin klo {a}–{b}", baseOne: "Viime yön pienin tuntiteho. Luku tarkentuu, kun öitä kertyy.", nightRan: "Viime yönä kävi", nightNone: "Viime yönä ei käynyt opetettuja laitteita.", nightHow: "Kello {a}–{b}. Laitteiden kilowattitunnit voivat olla arvioita.", nightAll: "Koti otti yön aikana verkosta yhteensä {a}.", baseWait: "Tarvitaan ainakin yksi mitattu yö.",
      cold: "Paljonko pakkanen vie?", weather: "Sää ja sähkö",
      coldD: "Jokainen päivä pisteenä: paljonko kylmempi aste lisää kulutusta ja oliko eilinen tavallinen", weatherD: "Ulkolämpötila ja päivien kulutus allekkain, ja mikä osa meni kylmyyteen",
      weatherFrom: "Ulkolämpötila haetaan", weatherFromHow: "Oma sensori valitaan alla olevasta kentästä. Ilmatieteen laitoksen piste on Home Assistantin sijaintia lähin, ja sen päivä näkyy vasta päivän päätyttyä.", w_own: "Omasta sensorista", w_fmi: "Ilmatieteen laitoksen lähimmältä mittauspisteeltä", temperature: "Oma ulkolämpötilan sensori", temperatureHow: "Sensorilla pitää olla tilastot, joten sää-entiteetti ei käy.", older: "Vanhempi mittari", olderHow: "Jos talon kulutusta on mitattu jo ennen Sähkötaulua, valitse sen energia tai teho. Sillä täytetään päivät, joilta Sähkötaululla ei ole tietoa.",
      leave: "Jätä pois vertailusta", leaveHow: "Laitteet, joiden käyttö ei riipu säästä, esimerkiksi kiuas. Niiden energia vähennetään päivän kulutuksesta.", compare: "Vertailun päivät", compareHow: "Monelta viime päivältä talon tavallinen kulutus lasketaan, 30–730.", bars: "Päivien määrä", barsHow: "Montako päivää palkkeina näytetään, 7–31.",
      homeAsk: "Täydennä talon tiedot", homeAskWhy: "Kerro lämmitystapa, niin näet lämpöhäviön (W/K).", homeLoss: "Lämpöhäviö", homeMore: "Sähköä lisää", perDegree: "astetta kohti", homePump: "Lämpöpumppu tuottaa lämpöä enemmän kuin kuluttaa sähköä, joten luku on sähkön lisäys eikä talon lämpöhäviö.", homeExtra: "Takan tai ilmalämpöpumpun lämpö ei näy sähkömittarissa, joten luku on sähkön lisäys eikä talon lämpöhäviö.", winterHow: "Laskettu {n} talvipäivästä (marras–helmikuu), jolloin aurinko lämmittää vähän. ± kertoo tilastollisen vaihtelun (95 %), ei kaikkia virhelähteitä.", sinceRenovation: "Mukana ovat vain remontin jälkeiset päivät.", winterWait: "Lämpöhäviö (W/K) näkyy, kun marras–helmikuun päiviä on {a} eri säillä (nyt {b}).", frost: "Kun on {a}", frostSub: "keskiteho, arvio", frostHow: "Pakkasteho on koko vuorokauden keskiarvo säävyöhykkeen mitoituspakkasella. Hetkellinen huippu on suurempi.", frostPump: "Lämpöpumpun hyöty pienenee kovalla pakkasella, joten todellinen tarve on todennäköisesti arviota suurempi.", frostZone: "Valitse säävyöhyke Talon tiedoista, niin näet tehontarpeen kovalla pakkasella.", areaTitle: "Ostosähkö 12 kk", areaWait: "kWh/m² näkyy, kun päiviä on {a} (nyt {b}).", areaNoHeat: "Ei sisällä talon lämmitystä", areaNormal: "säällä korjattu {a}", normalHow: "Säällä korjattu luku: lämmityksen osuus (noin {h} % sähköstä) on muutettu vastaamaan normaalivuotta 1991–2020, vertailupaikkakunta {p}. Lämmitystarveluku S17 oli {a}, normaalisti {b}. Muu sähkö on ennallaan. Vertailuluvut: Ilmatieteen laitos (CC BY 4.0).", areaWater: "Ostosähkö sisältää käyttöveden lämmityksen.", areaNoWater: "Käyttöveden lämmitys ei ole mukana ostosähkössä.", areaLeft: "Pois jätettyjä laitteita ei ole laskettu mukaan.", renoLess: "Remontin jälkeen {a} % vähemmän sähköä samassa säässä", renoMore: "Remontin jälkeen {a} % enemmän sähköä samassa säässä", renoSame: "Remontin jälkeen ei selvää muutosta samassa säässä", renoSub: "Talvipäiviä ennen {b}, jälkeen {c}.", renoWait: "Remontin vertailu näkyy, kun talvipäiviä on {a} kummaltakin puolelta (ennen {b}, jälkeen {c}).", renoHow: "Vertailu olettaa, että asumistapa, takan käyttö ja sisälämpötila pysyivät ennallaan.", gLoss: "Lämpöhäviö (W/K)", gMore: "Sähköä lisää (W/K)", gArea: "Ostosähkö (kWh/m²)",
      gLossWhat: "Kertoo, kuinka helposti talo päästää lämmön ulos: montako wattia lisää tarvitaan, kun ulkona kylmenee yhden asteen. Jos luku on {a} W/K, kymmenen astetta kylmempi sää vaatii {b} W lisää eli noin {c} kWh vuorokaudessa.", gMoreWhat: "Kertoo, montako wattia sähköä lisää tarvitaan, kun ulkona kylmenee yhden asteen. Jos luku on {a} W/K, kymmenen astetta kylmempi sää vaatii {b} W lisää eli noin {c} kWh vuorokaudessa.",
      gMoreScale: "Pieni luku tarkoittaa, että pakkanen lisää sähkön kulutusta vain vähän. Suuri luku tarkoittaa, että lisäys on iso: lämpöä karkaa paljon tai sitä tehdään enimmäkseen suoralla sähköllä. Yleistä tavallista lukua ei ole, koska se riippuu laitteista ja niiden käytöstä. Vertaa lukua omiin aiempiin talviisi.",
      gHouse: "Tavallinen {a} m²:n talossa", gSquare: "Tavallinen neliötä kohti (W/K jaettuna pinta-alalla)", gDirect: "Tavallinen suorassa sähkölämmityksessä Suomessa", gSmall: "Pieni", gUsual: "Tavallinen", gLarge: "Suuri", gUnder: "alle {a}", gOver: "yli {a}", gYours: "talosi: {a}",
      gLossSmall: "Talo pitää lämmön hyvin.", gLossUsual: "Tyypillinen omakotitalo.", gLossLarge: "Lämpöä karkaa paljon. Syy voi olla eristyksessä, ikkunoissa, vedossa tai ilmanvaihdossa.", gLossMore: "Iso talo saa isomman luvun, vaikka se olisi hyvin eristetty. Siksi rajat riippuvat pinta-alasta.",
      gAreaWhat: "Kertoo, paljonko sähköä ostat vuodessa lämmitettyä neliötä kohti. Mukana ovat lämmitys, kodin laitteet ja sähköllä lämmitetty käyttövesi. Esimerkiksi {a} kWh vuodessa ja {b} m² on {c} kWh/m².", gAreaSmall: "Ostosähköä kuluu vähän. Syynä voi olla hyvä eristys, takka, ilmalämpöpumppu tai aurinkopaneelit.", gAreaUsual: "Tyypillinen sähkölämmitteinen omakotitalo.", gAreaLarge: "Ostosähköä kuluu paljon. Syynä voi olla suuri lämpöhäviö, runsas lämpimän veden käyttö tai iso laite, kuten sähköauto.",
      gAreaMore: "Kylmä talvi, asukkaiden määrä ja sisälämpötila vaikuttavat lukuun.", gAreaPump: "Lämpöpumpulla luku on yleensä selvästi pienempi kuin suorassa sähkölämmityksessä, jossa tavallinen on noin {a}. Pieni luku kertoo, että pumppu ja eristys toimivat hyvin yhdessä. Suuri luku voi johtua sähkövastuksen käytöstä, lämpöhäviöstä tai isosta laitteesta, kuten sähköautosta.",
      gAreaNoHeat: "Kertoo, paljonko sähköä ostat vuodessa lämmitettyä neliötä kohti. Talon lämmitys ei ole mukana, joten lukua ei voi verrata sähkölämmitteiseen taloon. Pieni luku tarkoittaa, että kodin laitteet kuluttavat vähän, ja suuri, että ne kuluttavat paljon. Pienessä kodissa luku on helposti suurempi, koska samat laitteet jakautuvat pienemmälle alalle.",
      gAreaAsk: "Luku näkyy, kun annat lämmitetyn pinta-alan Talon tiedoissa.", gRough: "Rajat ovat suuntaa antavia arvioita, eivät energiatodistuksen luokkia.", gData: "Laskennan tiedot",
      howTitle: "Mistä luvut tulevat?",
      coldPick: "Valitse kortin asetuksista, mistä ulkolämpötila haetaan: omasta sensorista vai Ilmatieteen laitoksen lähimmältä mittauspisteeltä.", fmiFailed: "Ilmatieteen laitokselta ei saatu lämpötiloja. Kortti yrittää hetken päästä uudelleen.", fmiFar: "Ilmatieteen laitoksen lähin mittauspiste on yli 100 km päässä. Valitse kortin asetuksista oma sensori.", fmiFrom: "Lämpötila: Ilmatieteen laitos, {a}, {b} km kotoa.", coldNone: "Yhdeltäkään kokonaiselta päivältä ei ole vielä sekä kulutusta että lämpötilaa.", coldWait: "Vertailuun tarvitaan vähintään {a} päivää ja {b} asteen ero kylmien ja lämpimien päivien välille. Nyt päiviä on {c}.", coldOlder: "Jos kulutusta on mitattu jo ennen Sähkötaulua, valitse kortin asetuksista Vanhempi mittari. Sen päivät otetaan mukaan heti.", coldFlat: "Ulkolämpötila ei näytä juuri vaikuttavan kulutukseen.",
      coldEach: "Jokainen kylmempi aste lisää päivän kulutusta näin paljon.", coldCost: "Jokainen kylmempi aste lisää päivän kulutusta näin paljon, eli {a}.", perDayAxis: "kWh päivässä", outAxis: "Ulkona, päivän keskilämpö", outside: "Ulkona", power24: "Sähkö, kWh päivässä",
      yLess: "Eilen {a} % tavallista vähemmän", yMore: "Eilen {a} % tavallista enemmän", ySame: "Eilen kului tavalliseen tapaan", yHow: "Tässä säässä tavallinen on noin {a} kWh, eilen kului {b} kWh.",
      coldNote: "Piste on yksi päivä, {n} päivää. Viiva on talosi tavallinen kulutus ja vaalea alue sen tavallinen vaihtelu.", coldLimit: "Lämmitys alkaa, kun ulkona on noin alle {a}.", coldGuess: "Lämmityksen rajaksi on oletettu {a}, kunnes lämpimämpiä päiviä kertyy.", leftOne: "{a} ei ole mukana", leftN: "{n} laitetta ei ole mukana", leftWhy: "Käyttö ei riipu säästä, joten {n} päivän luvuista ja kuvasta on vähennetty tämä sähkö.", coldBought: "Luvuissa on vain verkosta ostettu sähkö.",
      share: "{n} päivän sähköstä arviolta näin suuri osa meni kylmyyteen: {a} kWh.", shareCost: "{n} päivän sähköstä arviolta näin suuri osa meni kylmyyteen: {a} kWh, noin {b}.", coldPart: "Kylmyyden osuus", restPart: "Muu kulutus", coldest: "Kylmin päivä {d}: {t}, {a} kWh.", coldestMost: "Kylmin päivä kulutti myös eniten. {d}: {t}, {a} kWh.",
      loading: "Haetaan historiaa…", failed: "Historiaa ei saatu haettua.",
      sauna: "Kiuas", car: "Auton lataus", water: "Lämminvesivaraaja", oven: "Uuni",
    },
    en: {
      costMore: "The use cost {a} more than {b}.", costLess: "The use cost {a} less than {b}.", costSame: "The use cost the same as {b}.", usedMore: "{a} more electricity was used than {b}.", usedLess: "{a} less electricity was used than {b}.", usedSame: "As much electricity was used as {b}.", inMonth: "in {m}", inYear: "in {m}", sameTime: "{b} by the same time", v_day: "yesterday", v_week: "last week", v_day_old: "on the day before", v_week_old: "in the week before", colder: "It was {a}° colder outside.", warmer: "It was {a}° warmer outside.", wholeMonth: "The whole of {m} is about {a}.", billTempHow: "The receipt tells whether it was colder or warmer outside than in the time it compares with. The sensor needs statistics.",
      fromTo: "{a}–{b}", nowBest: "Now", today2: "today", cheapHour: "the cheapest hour", cheapHours: "the cheapest {n} hours", bestThen: "{w} {d}, {a}.", bestNow: "{w} start now, {a}.", insteadNow: "Now {a}.", savesLittle: "The difference from now is so small that the time hardly matters.", savesOne: "{n}: you save about {a}", savesHow: "When {a} kWh is used then and not at once ({h} h)", savesAny: "10 kWh saves about {a}", savesThen: "When you use it then and not at once", usedToday2: "Used today", anyTime: "Any time", samePrice: "The price is the same in every hour.", noAhead: "The price sensor does not tell coming prices.", fewPrices: "There are not enough coming prices yet. Tomorrow's prices come at about 14:00 in Finland.", priceNow: "Price now", priceParts: "electricity, transfer and tax",
      now_: "Electricity now", now_D: "Whether all is well, what electricity costs and what still fits", path: "Page that a tap opens", pathHow: "Leave empty, and a tap opens the details of the sensor.", fine: "All is well", noChecks: "The meter is connected", checkFuse: "fuse", checkVolt: "voltages", checkHour: "this hour", full: "{p} over the main fuse", fullHow: "{a} A, main fuse {b} A. Reduce the load on this phase.", onPhase: "By the estimate the phase is now loaded by {n}.", tight: "{p} is near the limit", tightHow: "{a} A, main fuse {b} A.", voltOut: "The voltage is off", hourOver: "The hour is going over the ceiling", hourOverHow: "Forecast {a} kW, ceiling {b} kW.", noReading: "No connection to the meter", tNow: "Now", tSell: "Selling now", tToday: "Today", tRoom: "Still fits", tCheap: "Cheapest", tPrice: "Price now", tHour: "This hour", roomHow: "on phase {p}, {a} A", noRoom: "Does not fit", sameAll: "the same all the time", estimateHour: "forecast", newOne: "New appliance found, {a}", newAsk: "What is it? Answer on the Appliances card.",
      viewNow: "Now", viewApp: "Appliances", viewMoney: "Price", viewUse: "Use", dashD: "A ready view: summary, appliances, price and use",
      show_power_fee_bar: "Bar of the running hour", barHow: "Shows the use of the hour against the power ceiling", bar_auto: "When the power fee or its simulation is on", bar_always: "Always", bar_compact: "As one line until the ceiling is in danger", bar_none: "Never",
      hourNow: "This hour", atHour: "at\u00a0{a}", simulation: "simulation", ceilingMark: "ceiling {a}\u00a0kW", hourUsed: "Used {a}\u00a0kWh in this hour, forecast {b}\u00a0kW.", feeRises: "This raises the fee by {a}.", hourLine: "Hour {a}\u00a0/\u00a0{b}\u00a0kW",
      willRise: "Forecast {a}\u00a0kW, the fee would rise by {b}.", willCross: "Forecast {a}\u00a0kW is over the ceiling.", cutBy: "Cut {a}\u00a0kW for the next {m}\u00a0minutes.", crossed: "The ceiling was crossed.", crossedBy: "The ceiling was crossed, and the fee already rises by {a}.", crossing: "With the present use the rise is {a}.", yearLong: "The rise lasts 12 months at most.", nightShare: "At night {a}\u00a0kW is billed as {b}\u00a0kW",
      staysUnder: "Stays under the {a}\u00a0kW ceiling.", exceedsTop: "This hour is about to exceed the {a}\u00a0kW ceiling.", feeIn: "Power fee, {a}", feeInSim: "Power fee, {a}, simulation", feeOver: "{a}\u00a0kW − {b}\u00a0kW threshold = {c}\u00a0kW × {d}", feeAll: "{a}\u00a0kW × {b}", feeUnder: "The highest hour, {a}\u00a0kW, is under the {b}\u00a0kW threshold.", feeNone: "No full hour in this month yet.", feeFew: "The fee begins from the third full hour.",
      rule1: "The highest hour of the month decides.", rule1Over: "The highest hour of the month decides. The yellow part is over the threshold.", rule3: "The third highest hour decides.", rule12: "The highest hour of 12 months decides.", nightPart: "At night {a}\u00a0% of the power is counted.", guessedHours: "Some of the hours are estimated from statistics.",
      top_1: "Highest", top_2: "Second", top_3: "Billed", metered: "measured {a}\u00a0kW", nextRaises: "The next hour over {a}\u00a0kW raises the fee.", leaves12: "The peak is from {a} and leaves in {b}\u00a0days, on {c}. After that the highest is {d}\u00a0kW, which makes {e}.",
      powerFee: "Power fee", months: "{a}\u00a0mo", cheaper: "{n} of your company would cost about {a} less this month.", dearer: "{n} of your company would cost about {a} more this month.", sameCost: "{n} of your company would cost about the same this month.", withPower: "{a} with a power fee", simMonth: "Simulation, not in the sum: the power fee of 2029 would be {a} ({b}\u00a0kW × assumed price {c}).", simYear: "Simulation, not in the sum: the power fee of 2029 would be {a} in all for these months.",
      fromHour: "From {a} on the fee does not rise.", gridFee: "Transfer power fee +{a}", feeNote: "The sum is the rise of the network company's power fee in this month. It is not part of the electricity price.", feeNoteSim: "The sum is the rise of the network company's simulated power fee in this month. It is not part of the electricity price.",
      board: "Switchboard", fit: "Does it still fit?", gauges: "Show the phase gauges", gaugesHow: "Current against the main fuse", flow: "Where does the power go?", volt: "Is the supply healthy?",
      boardD: "Phases against the main fuse and the home's power now", fitD: "Tells which appliances you can still switch on",
      flowD: "Power from the grid and panels to appliances", voltD: "Phase voltages and deviations",
      buying: "Buying from the grid", selling: "Selling to the grid", fuse: "Main fuse 3 × {a} A", noMeter: "Add a meter first: Settings, Devices & services, Sähkötaulu.",
      noPhases: "This meter gives no phase currents.", noVolt: "This meter gives no voltages.", noData: "The meter gives no data right now.",
      
      on: "On", unknown: "No data", pickLoads: "Add appliances in the card settings.",
      grid: "Grid", other: "Other use", sale: "Sold", idle: "No consumption right now.",
      ok: "All phases are within the allowed range.", out: "{p} is outside the range 207–253 V.",
      skew: "The phase voltages differ by {a} V. If lights brighten or dim by themselves, call the fault service of your grid company.",
      device: "Meter", title: "Title", entities: "Circuits and appliances", loads: "Appliances", taught: "Show taught appliances", name: "Name", power: "Power", phases: "Phases", entity: "Switch or power sensor", three: "Three phases",
      appl: "Appliances", applD: "Teach the appliances that use power and answer when a new one is found", noLearn: "This meter gives no phase powers, so appliances cannot be recognised.",
      nothing: "No appliances are known yet.", nothingHow: "The meter sees only the whole home. First teach an appliance that uses a lot, such as a sauna heater. Later Sähkötaulu asks about loads that repeat.", nothingShort: "No appliances are known yet. Teach them in the Appliances card.",
      teach: "Teach an appliance", which: "Which appliance?", ownName: "Another name", go: "Continue", back: "Cancel", offFirst: "Make sure the appliance is off now.", howBig: "Teaching notices an appliance that takes at least about 300 W on one phase. Below 500 W it is recognised less surely.", smaller: "A smaller appliance needs its own meter, such as a metering plug.", turnOn: "{a}: switch it on now", waitStep: "Sähkötaulu is waiting for the power to jump. Do not switch anything else on.", noStep: "No jump was seen", noStepWhy: "The appliance may take less than about 300 W, or its power rises slowly like that of an inverter heat pump. It then needs its own meter, such as a metering plug.",
      started: "{a} just switched on. Phases: {p}.", isThis: "This is it: {a}", again: "Try again", mixes: "This looks the same as {a}, so they may be mixed up.", ownMeter: "This appliance has its own meter", ownMeterNow: "Power meter in Home Assistant, now {a}", ownMeterIdle: "Power meter in Home Assistant", ownMeterRun: "A run that the card marked as {a} shows in this meter at the same time.", ownMeterNew: "The run of an unknown appliance shows in this meter at the same time.", cardSaid: "The card marked: {a}", cardNew: "The card: unknown appliance", meterSaid: "The meter: {a}", linkHow: "When you link the meter, {b} gets its own row and its runs are no longer marked as {a}.", linkNewHow: "When you link the meter, {b} gets its own row and its power comes from the meter.", linkSameHow: "When you link the meter, the power of {a} comes from it and is no longer an estimate.", link: "Link {a}", linkMeter: "Link the meter", isKnown: "It measures {a}", notSame: "Not the same one", foundNew: "A new appliance was found", strangerOn: "An unknown appliance is on", strangerOff: "An unknown appliance was just on", ran: "Has run {n} times, usually {d} at a time. Phases: {p}.", ranAt: "Has run {n} times, usually around {h} and {d} at a time. Phases: {p}.", least: "at least {n}", what: "What is this?", otherOne: "Something else", dunno: "I don't know",
      about: "about {a}", recognised: "recognised", wasNot: "It is not on", swapTo: "Change to {a}", rename: "Rename", addNote: "Add a note", editNote: "Edit the note", delNote: "Remove the note", noteFor: "Note: {a}", noteHow: "Free text, for example what the appliance or group consists of.", forget: "Remove", forgetSure: "Really remove", details: "Show history", estimateShort: "The figures of the appliances are estimates.", limitNow: "New appliances are suggested from {a} W up", limitSet: "Change the limit", estimate: "Recognised figures are estimates. Free current always comes from the meter.", adminOnly: "Only an administrator can teach appliances.", actFailed: "The change failed. Try again.", phase: "Phase {p}", unnamed: "Not recognised",
      pump: "Heat pump", nowTab: "Appliances", pastTab: "What has run", prev: "Previous day", next: "Next day", baseUse: "Base use", baseAll: "about {a} W all the time", knownUse: "Known", newUse: "Unknown", smallUse: "Other use", smallHow: "Small and steady loads that cannot be told apart, and unknown loads under {a} W.", times: "{n} times", once: "Once", nameIt: "Name it", unknownIs: "Unknown {a}", briefOne: "And one small or short unknown load.", briefs: "And {n} small or short unknown loads.", nothingRan: "No runs are remembered from this day.", pastNote: "Unknown loads are told apart by power and phases. Two similar appliances may show as one. Runs are remembered for about a week.", still: "running now", dropHow: "All its runs are removed, also from other days. The energy moves to Other use. If the same load runs again, it starts from the beginning.",
      partsN: "{n} parts", part: "Part {n}", partOn: "on", partOff: "off", firstPart: "{a}: switch one part on", firstPartHow: "For example one plate at full power. Do not switch anything else on.", partFound: "Part {n} was found", partOffNow: "Switch it off and wait until the card asks for the next one.", nextPart: "Switch the next part on", nextPartHow: "When you have gone through all parts, press Done. You can name the parts after that.", partKnown: "This part is already known", ready: "Done", breakIn: "Teaching is paused", breakHow: "Go on if parts are still missing.", goOn: "Go on teaching",
      group: "Create a group", groupName: "Name of the group", lights: "Lighting", media: "Entertainment", heat: "Heating", farm: "Farm", addPart: "Add parts", addTo: "Add parts: {a}", byMeter: "Teach the parts one by one", byMeterHow: "Switch them on in turn. Good for large loads, such as the plates of a cooker. Also for an appliance with several power levels.", byEntity: "Choose from Home Assistant", byEntityHow: "Measuring plugs, lights and switches.", byMove: "Move a taught appliance here", byMoveHow: "The appliance's own sensors and history are removed.", whichMove: "Which appliance is moved?",
      find: "Search by name", pickParts: "Choose the parts", noneHere: "There are no suitable lights, switches or power sensors.", watts: "Power of one light or switch (W)", rate: "Change the power", rateFor: "Power: {a}", rateHow: "Give the power that it uses when fully on. The new power counts from now on, and the kilowatt-hours so far stay.", ratedOn: "about {a} when on", save: "Save", wattsHow: "A switch and a light do not tell their power. Dimming is estimated.", addN: "Add {n}", meas: "measured", isPart: "Is this a part of {a}?", yesPart: "Yes, {a}", orPart: "Or a part of", sameAs: "The same appliance as", orNew: "Or a new appliance",
      stove: "Cooker or oven", kettle: "Kettle", dish: "Dishwasher", wash: "Washing machine", dryer: "Tumble dryer", min: "min", h: "h",
      running: "Running", pausing: "Pausing", usedToday: "today", roomOn: "free on the tightest phase, {p}", roomMax: "free at most, tightest phase {p}", sells: "selling", resting: "Resting", mute: "Leave in background", mutedN: "In the background {n}", mutedHow: "These are not shown as appliances. Their use is a part of Other use of the day.", unmute: "Recognise again", mutedToo: "The use of the appliances left in the background is here too.", twinsMute: "If it does not matter to you, open the appliance and press Leave in background.", twins: "{a} can be mixed up", twinsWhy: "The meter sees only the power and the phase, not the appliance. These look the same to it, so the card may show the wrong name.", twinsHow: "A metering plug can help: add the appliance with the plus icon and Choose from Home Assistant. Appliances without a meter of their own can still be mixed up with each other.", maybe: "May also be {a}", onePart: "one part: {a}", changeIcon: "Change the icon", iconFor: "Icon: {a}", autoIcon: "Choose by the name", noneOn: "No taught appliance is on now.", stopped: "Stopped {a} ago", lastRun: "Last run {d} at {t}", plus: "Add", plusWhat: "What do you want to add?", newHow: "An appliance that uses a lot. You switch it on when the card asks.", groupHow: "Many parts on one row, such as the plates of a cooker or the lights of the home.", oneHow: "An appliance with its own power sensor, such as a metering plug. Also a single light or switch.", pickOne: "Choose the appliance", noneOne: "There are no free power sensors, lights or switches.", oneName: "Name on the card", oneWatts: "Power when fully on (W)", oneMeas: "The power comes from this sensor. The appliance does not need teaching.", oneAdd: "Add the appliance", oneOther: "Choose another", near: "near the limit", overWord: "over the limit",
      overload: "Overload: {p} has been above the main fuse for at least a minute. Switch off one of its loads.", brief: "{p} is briefly above the main fuse. A short peak is normal when a motor starts.",
      sunStops: "The figure allows for your own production stopping.", sunOver: "If your own production stops, {p} exceeds the main fuse by {a} A.", hidden: "Your own production may hide load and its phases are not known. There may be less room.",
      pick: "Choose the appliances you want on at the same time and see which phases they load.", fitsAll: "Fits", fitsBarely: "Barely fits", fitsNot: "Does not fit", fitsMaybe: "May fit", leaves: "{a} A is left on the tightest phase, {p}.", exceedsBy: "{p} would be over by {a} A.", fullNow: "It is already full. {p} would be over by {a} A.",
      paused: "Pausing, room reserved", groupFuse: "Only the main fuse is counted. The appliance's own circuit breaker may limit earlier.", and: "and",
      own: "Own production", ownPart: "Your own production is not measured, so part of the consumption is missing here.",
      tryIt: "Try the alarm", tryLook: "Looking for the neutral fault automation…", tryAsk: "Try the alarm?", tryHow: "The card turns red and the phones get a critical notification. Both say TRIAL. The notification may sound even on silent, 3 times at most.", tryTell: "Tell the others at home first.", tryGo: "Try now", tryCard: "Try only the card", tryEnd: "End the trial in the card",
      tryNone: "Phones get no alarm yet", tryNoneHow: "No neutral fault automation was found. Import the ready blueprint and choose the phones.", tryOff: "The neutral fault automation is off", tryOffHow: "Phones get no alarm until you turn the automation on.", tryOpen: "Open the automation", tryOld: "The blueprint of the automation is old", tryOldHow: "An old blueprint cannot be tried from the card, because the notification could look real. Import the blueprint again and choose the phones.", tryImport: "Import the blueprint",
      trialMark: "TRIAL", trialCard: "This is not a real warning. Do not call the fault service.", trialPhone: "Check that the phone sounds, and acknowledge the notification.", trialNoPhone: "No notification was sent to phones.", trialFailed: "The automation could not be started, so the phones may not have got a notification.", trialSays: "A real warning reads like this:",
      neutral: "Possible neutral fault", neutralWhy: "One phase has been too high and another too low. This can be life-threatening.", n1: "Do not touch electrical appliances with a metal casing, water taps, a metal sink or metal parts of the switchboard. They may carry a dangerous voltage.", n2: "Turn off the main switch only if you can reach it without touching metal parts. Use one hand and dry leather or rubber gloves, and avoid damp rooms. If you cannot reach it, do not touch the switchboard.",
      n3: "Call the fault service of your grid company", n4: "If you turned the power off, keep it off until the fault is repaired and the grid company says you can turn it on.", n5: "If you notice smoke, fire or a smell of burning, leave and call 112.", neutralNote: "This card does not replace the monitoring of the meter or the grid company.", phone: "Fault service number of the grid company", phoneHow: "Leave empty to show the number in the settings of Sähkötaulu.",
      clock: "When is it cheap?", peak: "Is an expensive hour coming?", receipt: "Electricity receipt", base: "What runs at night?",
      clockD: "The price of the coming hours, the cheapest time and the saving", peakD: "Forecast whether this hour exceeds the power limit",
      receiptD: "Electricity cost of a day, a week, a month and a year by appliance", baseD: "Constant base load and its yearly cost",
      tomorrow: "tomorrow", now: "now", hour: "At {a}", used: "{a} kWh", hours: "Length of the cheapest period in hours",
      clockNoPrice: "There is no price. Give it in the settings of Sähkötaulu.",
      stays: "Stays under the {a}\u00a0kW limit.", exceeds: "This hour goes over the {a}\u00a0kW limit.", moveLoad: "Move a load to the next hour", roomLeft: "{a}\u00a0kW below the limit.", nextHour: "The next hour starts in {m}\u00a0min.", canWait: "Could {n} wait {m}\u00a0min?", takesMost: "It takes the most now, {a}.", waitGives: "Without it the hour would end at about {a}\u00a0kW.", waitOver: "Without it the hour would be about {a}\u00a0kW, still over the limit.", hours: "Today's hours", hoursTop: "Today's hours. Highest {a}\u00a0kW, {b}.", limitMark: "limit {a}\u00a0kW",
      peakNote: "The pale bar is a forecast. The limit is only for comparison, because no power fee is set. If your transfer bill has one, add it in the settings.", monthPeak: "Highest hour of the month", noPeak: "No full hour yet",
      readerPage: "Open the reader's own page. Works only in the home network.",
      swing: "How does the power vary?", swingD: "Phases now, the day's power and the swings of the week in kilowatts or amperes", unit: "Unit when the card opens", home: "Whole home", busiest: "Busiest phase", isNow: "{a} now", week: "Week", mean: "average", span: "lowest to highest", usual: "usually", mainFuse: "main fuse {a} A", peakAt: "{a} at {b}", rangeOf: "{a}: lowest {b}, highest {c}, average {d}", noDayShort: "no data", lastHours: "Last three hours",
      day: "Day", month: "Month", year: "Year", before: "Previous", later: "Next", highest: "Highest: {a} {b}", usage: "Use", soFar: "Total so far", changes: "Show changes opened", changesHow: "Otherwise the list of changed contracts is closed, and a tap opens it.", changesN: "{n} changes", changesLast: "latest {a}", c_elec_company: "New electricity company", c_elec_contract: "New electricity contract", c_elec_price: "New electricity price", c_elec_margin: "New electricity price", c_elec_month: "New monthly electricity fee", c_move_company: "New network company", c_move_contract: "New transfer contract", c_move_fuse: "New main fuse", c_move_price: "New transfer price", c_move_low: "New transfer price", c_move_tax: "New electricity tax", c_move_month: "New monthly transfer fee", c_move_power: "New power fee", p_low: "Other hours", p_margin: "Margin", p_tax: "Electricity tax", p_month: "Monthly fee", p_power: "Power fee", newTerms: "new terms", perKw: "{a}/kW", k_spot: "Spot price", k_fixed: "Fixed price", k_cozify: "Cozify HAN", k_sensor: "Price sensor", weekFee: "Monthly fees, about {b} a week, are not included.", since: "Counted since {a}.", today: "Today", yesterday: "Yesterday", total: "Total", rest: "Other use", noDay: "There is no data for this day yet.", noTime: "There is no data for this time.",
      fromWhat: "Where the sum comes from", prices: "Price settings", change: "Change settings", toPrices: "Change prices and fees", toPage: "Opens the Sähkötaulu settings page", noTransfer: "No transfer price given", oFrom: "Price comes from", o_cozify: "Cozify HAN", o_cozify_spot: "Cozify HAN, spot price", o_cozify_fixed: "Cozify HAN, fixed price", o_fixed: "Fixed price", o_sensor: "Price sensor", o_spot_cozify: "Spot price, Cozify HAN", o_spot_porssisahko: "Spot price, porssisahko.net", o_spot_spot_hinta: "Spot price, spot-hinta.fi", oBackup: "{a} (backup)", sMargin: "Margin", k_general: "General transfer", k_night: "Night transfer", k_season: "Seasonal transfer", sSeller: "Electricity company", sWho: "Network company", sChecked: "Price checked on {a}.", sOld: "Compare the price with your bill.", sMonth: "Monthly transfer fee", perMonth: "{a}/month", sElec: "Electricity", sMove: "Transfer", sTax: "Electricity tax", monthFees: "Monthly fees", monthFee: "About {b} a day. Not included in the total of the day, because it is the same even if you use no electricity.", sFee: "Monthly electricity fee", sEnds: "Contract ends", ended: "ended", sNext: "New price from {a}", newFrom: "{n} begins {a} {b}", newContract: "The new electricity contract", inDays: "in {n} days", o_spot: "Spot price", moveShort: "The transfer is included from the time it was added to the settings.", partPrice: "The price is missing for part of the day, so the real sum is higher.", ownPower: "Appliances also used your own production, so no cost is shown for them.", noPrice: "There is no price. Choose in the integration's settings where the price comes from.",
      baseYear: "About {a} kWh a year.", baseCost: "About {a} kWh or {b} a year. Every 100 watts less saves about {c}.", baseNote: "Each bar is the use of a night from {b} to {c}, {a} nights. The large figure is the median of their lowest hourly powers.", nights: "Number of nights", nightsHow: "How many nights are shown as bars, 2–14.", nightMost: "Most {a}", nightLeast: "Least {a}", nightLast: "Last night", nightHigh: "Highest {a}–{b}", nightLow: "Lowest {a}–{b}", baseOne: "The lowest hourly power of last night. The figure gets better as nights add up.", nightRan: "Ran last night", nightNone: "No taught appliance ran last night.", nightHow: "From {a} to {b}. The kilowatt-hours of appliances may be estimates.", nightAll: "The home took {a} from the grid during the night.", baseWait: "At least one measured night is needed.",
      cold: "What does the cold take?", weather: "Weather and power",
      coldD: "Each day as a dot: how much a colder degree adds to the use, and whether yesterday was usual", weatherD: "Outdoor temperature above the use of each day, and the part that went to the cold",
      weatherFrom: "Outdoor temperature comes from", weatherFromHow: "Choose your own sensor in the field below. The station of the Finnish Meteorological Institute is the one nearest to the location in Home Assistant, and its day shows only after the day has ended.", w_own: "My own sensor", w_fmi: "The nearest station of the Finnish Meteorological Institute", temperature: "My outdoor temperature sensor", temperatureHow: "The sensor needs statistics, so a weather entity does not work.", older: "Older meter", olderHow: "If the use of the home was measured before Sähkötaulu, choose its energy or power. It fills the days that Sähkötaulu has no data for.",
      leave: "Leave out of the comparison", leaveHow: "Appliances whose use does not depend on the weather, such as a sauna heater. Their energy is taken off the use of the day.", compare: "Days to compare", compareHow: "From how many of the latest days the usual use of the home is worked out, 30–730.", bars: "Number of days", barsHow: "How many days are shown as bars, 7–31.",
      homeAsk: "Tell about the house", homeAskWhy: "Tell how the house is heated to see its heat loss (W/K).", homeLoss: "Heat loss", homeMore: "More electricity", perDegree: "per degree", homePump: "A heat pump gives more heat than the electricity it uses, so this is the added electricity and not the heat loss of the house.", homeExtra: "The heat of a fireplace or an air source heat pump is not seen by the meter, so this is the added electricity and not the heat loss of the house.", winterHow: "Counted from {n} winter days (November–February), when the sun warms little. ± is the statistical variation (95 %), not every source of error.", sinceRenovation: "Only the days after the renovation are counted.", winterWait: "The heat loss (W/K) is shown when there are {a} days from November to February in different weather (now {b}).", frost: "At {a}", frostSub: "average power, estimate", frostHow: "The power is the average of a whole day at the design temperature of the climate zone. The momentary peak is higher.", frostPump: "A heat pump helps less in hard frost, so the real need is likely higher than the estimate.", frostZone: "Choose the climate zone in the facts of the house to see the power needed in hard frost.", areaTitle: "Bought, 12 months", areaWait: "kWh/m² is shown when there are {a} days (now {b}).", areaNoHeat: "The heating of the house is not included", areaNormal: "weather corrected {a}", normalHow: "Weather corrected number: the part of heating (about {h} % of the electricity) is changed to match the normal year 1991–2020 at the reference place {p}. The heating degree days S17 were {a}, normally {b}. Other electricity is unchanged. Reference values: Finnish Meteorological Institute (CC BY 4.0).", areaWater: "The bought electricity includes the heating of tap water.", areaNoWater: "The heating of tap water is not in the bought electricity.", areaLeft: "The appliances left out are not counted.", renoLess: "{a} % less electricity in the same weather since the renovation", renoMore: "{a} % more electricity in the same weather since the renovation", renoSame: "No clear change in the same weather since the renovation", renoSub: "Winter days before {b}, after {c}.", renoWait: "The renovation is compared when there are {a} winter days on both sides (before {b}, after {c}).", renoHow: "The comparison assumes that the way of living, the use of the fireplace and the indoor temperature stayed the same.", gLoss: "Heat loss (W/K)", gMore: "More electricity (W/K)", gArea: "Bought electricity (kWh/m²)",
      gLossWhat: "Tells how easily the house lets heat out: how many more watts are needed when it gets one degree colder outside. If the number is {a} W/K, weather ten degrees colder takes {b} W more, or about {c} kWh a day.", gMoreWhat: "Tells how many more watts of electricity are needed when it gets one degree colder outside. If the number is {a} W/K, weather ten degrees colder takes {b} W more, or about {c} kWh a day.",
      gMoreScale: "A small number means that frost adds only a little to the use of electricity. A large number means that it adds a lot: much heat escapes, or most of the heat is made with direct electricity. There is no general usual number, because it depends on the appliances and how they are used. Compare the number with your own earlier winters.",
      gHouse: "Usual for a house of {a} m²", gSquare: "Usual for a square metre (W/K divided by the floor area)", gDirect: "Usual with direct electric heating in Finland", gSmall: "Small", gUsual: "Usual", gLarge: "Large", gUnder: "under {a}", gOver: "over {a}", gYours: "your house: {a}",
      gLossSmall: "The house keeps its heat well.", gLossUsual: "A typical detached house.", gLossLarge: "Much heat escapes. The reason can be the insulation, the windows, draughts or the ventilation.", gLossMore: "A big house gets a bigger number even when it is well insulated. That is why the limits depend on the floor area.",
      gAreaWhat: "Tells how much electricity you buy in a year for each heated square metre. It includes the heating, the appliances of the home and tap water heated with electricity. For example, {a} kWh a year and {b} m² is {c} kWh/m².", gAreaSmall: "Little electricity is bought. The reason can be good insulation, a fireplace, an air source heat pump or solar panels.", gAreaUsual: "A typical detached house with electric heating.", gAreaLarge: "Much electricity is bought. The reason can be a large heat loss, a lot of hot water or a big appliance, such as an electric car.",
      gAreaMore: "A cold winter, the number of people and the indoor temperature affect the number.", gAreaPump: "With a heat pump the number is usually clearly smaller than with direct electric heating, where about {a} is usual. A small number tells that the pump and the insulation work well together. A large number can come from the use of an electric heater, the heat loss or a big appliance, such as an electric car.",
      gAreaNoHeat: "Tells how much electricity you buy in a year for each heated square metre. The heating of the house is not included, so the number cannot be compared with a house heated with electricity. A small number means that the appliances of the home use little, and a large number that they use much. A small home easily gets a larger number, because the same appliances are divided by fewer square metres.",
      gAreaAsk: "The number is shown when you give the heated floor area in the facts of the house.", gRough: "The limits are rough estimates, not classes of an energy certificate.", gData: "How they are counted",
      howTitle: "Where do the numbers come from?",
      coldPick: "Choose in the card settings where the outdoor temperature comes from: your own sensor or the nearest station of the Finnish Meteorological Institute.", fmiFailed: "The Finnish Meteorological Institute gave no temperatures. The card tries again in a moment.", fmiFar: "The nearest station of the Finnish Meteorological Institute is over 100 km away. Choose your own sensor in the card settings.", fmiFrom: "Temperature: Finnish Meteorological Institute, {a}, {b} km from home.", coldNone: "No full day has both the use and the temperature yet.", coldWait: "The comparison needs at least {a} days and a difference of {b} degrees between cold and warm days. There are {c} days now.", coldOlder: "If the use was measured before Sähkötaulu, choose Older meter in the settings of the card. Its days are added at once.", coldFlat: "The outdoor temperature does not seem to affect the use much.",
      coldEach: "Each colder degree adds about this much to the use of a day.", coldCost: "Each colder degree adds about this much to the use of a day, or {a}.", perDayAxis: "kWh a day", outAxis: "Outside, average of the day", outside: "Outside", power24: "Electricity, kWh a day",
      yLess: "Yesterday {a}% less than usual", yMore: "Yesterday {a}% more than usual", ySame: "Yesterday's use was usual", yHow: "In this weather about {a} kWh is usual. Yesterday took {b} kWh.",
      coldNote: "Each dot is a day, {n} days. The line is the usual use of your home and the pale area its usual variation.", coldLimit: "Heating starts when it is below about {a} outside.", coldGuess: "The heating limit is assumed to be {a} until there are warmer days.", leftOne: "{a} is left out", leftN: "{n} appliances are left out", leftWhy: "The use does not depend on the weather, so this electricity is taken off the figures and the picture of {n} days.", coldBought: "The figures have only the electricity bought from the grid.",
      share: "About this much of the electricity of {n} days went to the cold: {a} kWh.", shareCost: "About this much of the electricity of {n} days went to the cold: {a} kWh, about {b}.", coldPart: "Part of the cold", restPart: "Other use", coldest: "The coldest day, {d}: {t}, {a} kWh.", coldestMost: "The coldest day also used the most. {d}: {t}, {a} kWh.",
      loading: "Loading history…", failed: "Could not load the history.",
      sauna: "Sauna heater", car: "Car charging", water: "Water heater", oven: "Oven",
    },
  };
  const lang = (hass) => ((hass?.locale?.language || hass?.language || navigator.language || "en").startsWith("fi") ? "fi" : "en");
  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
  const STRANGE = "var(--purple-color,#9c27b0)"; // the colour of loads without a name
  const PHASES = ["L1", "L2", "L3"];
  const DOMAIN = "sahkotaulu";
  const VOLT = 230;
  const NEAR = 0.8;

  const CSS = `
    /* The colours of the Energy dashboard and the theme: blue is bought, orange own production, violet sold */
    :host{scroll-margin-top:calc(var(--header-height,56px) + var(--safe-area-inset-top,env(safe-area-inset-top,0px)) + 8px);--buy:var(--energy-grid-consumption-color,#488fc2);--sun:var(--energy-solar-color,#ff9800);--sell:var(--energy-grid-return-color,#8353d1);--price:var(--teal-color,#009688);--move:color-mix(in srgb,var(--indigo-color,#3f51b5) 78%,#fff);--fee:#c58a3b;--warn:var(--warning-color,#ffa600);--bad:var(--error-color,#db4437);--load:var(--buy);--accent:var(--primary-color,#009ac7);--soft:color-mix(in srgb,var(--primary-text-color) 7%,transparent);-webkit-tap-highlight-color:transparent}
    :host(.dark){--soft:color-mix(in srgb,var(--primary-text-color) 11%,transparent)}
    ha-card{padding:16px;font-size:var(--ha-font-size-m,14px);line-height:1.45;height:100%;box-sizing:border-box;color:var(--primary-text-color);display:flex;flex-direction:column;container-type:inline-size;overflow:hidden}
    h2{font-size:var(--ha-font-size-l,16px);font-weight:500;line-height:1.3;margin:0 0 8px;color:var(--secondary-text-color)}
    p{margin:12px 0 0;line-height:1.45}.dim{color:var(--secondary-text-color)}.bad{color:var(--bad);font-weight:600}
    button{font:inherit;color:inherit;background:none;border:0;padding:0;margin:0;text-align:inherit;cursor:pointer;min-width:0}
    button:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}h3{font-size:var(--ha-font-size-xl,20px);font-weight:500;line-height:1.3;margin:0}ha-state-icon{--mdc-icon-size:24px;--ha-icon-display:block}
    .hero{display:flex;flex-wrap:wrap;gap:12px 40px;margin-bottom:20px}.hero button,.hero div{display:block}.hero span{display:block;font-size:14px;color:var(--secondary-text-color);margin-top:2px}
    .big{display:block;font-size:36px;font-weight:400;line-height:1.1;font-variant-numeric:tabular-nums;white-space:nowrap}.big small{font-size:18px;margin-left:4px;color:var(--secondary-text-color)}
    .phases{display:grid;gap:12px}.phases.cmp{--load:var(--state-inactive-color,#9e9e9e)}.phase{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 10px;width:100%;font-variant-numeric:tabular-nums}.phase b{font-weight:500}.phase em{font-style:normal;font-size:13px;color:var(--secondary-text-color);margin-left:6px}.phase>span:nth-child(2){text-align:right}
    .strip{grid-column:1/-1;height:24px;position:relative;border-radius:6px;overflow:hidden;background:var(--soft);-webkit-mask:repeating-linear-gradient(90deg,#000 0 calc(100%/var(--n) - 2px),transparent 0 calc(100%/var(--n)));mask:repeating-linear-gradient(90deg,#000 0 calc(100%/var(--n) - 2px),transparent 0 calc(100%/var(--n)))}
    .strip i{position:absolute;inset:0 auto 0 0;background:var(--load);transition:width .4s,left .4s}.strip i.add{background:var(--buy)}.near .strip i:not(.add){background:linear-gradient(90deg,var(--load) 0 var(--edge),var(--warn) var(--edge))}.sells .strip i{background:var(--sell)!important}.over .strip i{background:var(--bad)!important}.over b,.over em{color:var(--bad)}
    .rail{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin-top:22px}
    .rail button{display:grid;grid-template-columns:36px minmax(0,1fr);gap:0 10px;align-items:center;align-content:center;min-height:56px;box-sizing:border-box;background:var(--soft);border-radius:var(--ha-border-radius-lg,12px);padding:8px 10px;line-height:1.35;overflow-wrap:anywhere}
    .rail ha-state-icon{grid-row:1/3}.rail ha-state-icon,.item ha-state-icon,.idle ha-state-icon{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;--tile:var(--state-inactive-color,#9e9e9e);color:var(--tile);background:color-mix(in srgb,var(--tile) 20%,transparent)}.on ha-state-icon{--tile:var(--state-active-color,#ffc107)!important}.rail b{font-weight:500}.rail span{font-size:var(--ha-font-size-s,12px)}
    .loads{display:grid;margin-top:20px}.loads button{display:grid;grid-template-columns:24px minmax(0,1fr) auto;gap:0 12px;align-items:center;min-height:48px;padding:6px 0;line-height:1.35}.loads button[disabled]{cursor:default}.loads .dim{display:block}.loads button>span:last-child{text-align:right;color:var(--secondary-text-color)}.loads button>span.bad:last-child{color:var(--bad)}.loads .rise{grid-area:2/2/3/-1}.loads .rise b{display:block;font-weight:500}.loads .rise b,.loads button>span.cost:last-child{color:color-mix(in srgb,var(--warn) 62%,#3a2000)}:host(.dark) .loads .rise b,:host(.dark) .loads button>span.cost:last-child{color:var(--warn)}
    .tick{width:20px;height:20px;border-radius:4px;border:2px solid var(--secondary-text-color);box-sizing:border-box;display:grid;place-items:center}[aria-pressed=true] .tick{background:var(--accent);border-color:var(--accent)}[aria-pressed=true] .tick::after{content:"";width:5px;height:9px;border:solid var(--text-primary-color,#fff);border-width:0 2px 2px 0;transform:translateY(-1px) rotate(45deg)}[disabled] .tick{border-style:dotted}
    ha-button{display:block;width:100%;min-height:40px;margin-top:8px}ha-button:not(:defined){box-sizing:border-box;min-height:40px;padding:9px 16px;text-align:center;border-radius:9999px;background:var(--soft);font-weight:500;cursor:pointer}ha-button.go:not(:defined){background:var(--accent);color:var(--text-primary-color,#fff)}.duo{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:0 8px}
    .chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}.chips button{min-height:40px;padding:0 14px;border-radius:var(--ha-border-radius-md,8px);border:1px solid var(--divider-color)}
    input{font:inherit;color:inherit;width:100%;box-sizing:border-box;height:48px;font-size:16px;border-radius:var(--ha-border-radius-md,8px);border:1px solid var(--divider-color);background:var(--soft);padding:0 14px}input:focus{outline:2px solid var(--accent);outline-offset:-1px}
    textarea{font:inherit;color:inherit;width:100%;box-sizing:border-box;font-size:16px;line-height:1.4;border-radius:var(--ha-border-radius-md,8px);border:1px solid var(--divider-color);background:var(--soft);padding:10px 14px;margin-top:14px;resize:vertical}textarea:focus{outline:2px solid var(--accent);outline-offset:-1px}.more .note,.panel .note{white-space:pre-wrap;overflow-wrap:anywhere;margin:2px 0 10px}
    .mine{display:flex;gap:14px;align-items:center;margin-top:10px;line-height:1.35}.mine ha-icon{--mdc-icon-size:26px;width:48px;height:48px;flex:none;border-radius:50%;display:grid;place-items:center;color:var(--accent);background:color-mix(in srgb,var(--accent) 16%,transparent)}.mine>span{min-width:0;overflow-wrap:anywhere}.mine b{font-size:22px;font-weight:500;line-height:1.2}.both{margin:16px 0;display:grid;gap:12px}.both>div:not(.ticks){display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 12px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.both .track{grid-column:1/-1;margin-top:4px}.ticks{position:relative;height:16px;margin-top:-8px;font-size:var(--ha-font-size-s,12px);color:var(--secondary-text-color);font-variant-numeric:tabular-nums}.both .track i{border-radius:4px}.ticks span{position:absolute;white-space:nowrap;transform:translateX(-50%)}
    .ask{border-bottom:1px solid var(--divider-color);padding-bottom:16px;margin-bottom:8px}.ask .big{margin-top:8px}.item{display:grid;grid-template-columns:36px minmax(0,1fr) auto;gap:12px;align-items:center;width:100%;min-height:56px;padding:6px 0;line-height:1.35}.item>span:last-child{text-align:right}.item .off{color:var(--secondary-text-color)}.lane{padding:10px 0 12px;width:100%;display:block}.lane .top{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px;line-height:1.35;overflow-wrap:anywhere}.lane .top>span:last-child{text-align:right;font-variant-numeric:tabular-nums}.track{display:block;position:relative;height:14px;margin-top:8px;border-radius:4px;overflow:hidden;background:var(--soft)}.lined{display:block;position:relative}.days{display:grid;grid-template-columns:78px minmax(0,1fr);gap:10px 12px;align-items:center;margin:14px 0 18px}.days .track{margin-top:0}.days .hours{grid-column:2;margin-top:-2px}.lined.today .track{background:linear-gradient(90deg,var(--soft) var(--n),color-mix(in srgb,var(--soft) 32%,transparent) var(--n))}.lined.today::after{content:"";position:absolute;left:min(calc(var(--n) + 1.5px),calc(100% - 2px));top:-4px;bottom:-4px;width:2px;border-radius:1px;background:var(--primary-text-color)}.track i{position:absolute;top:0;bottom:0;min-width:3px;background:var(--c)}.hours b{position:absolute;top:0;transform:translateX(-50%);padding:0 7px;border-radius:9px;background:var(--primary-text-color);color:var(--card-background-color,#fff);font-weight:500;white-space:nowrap}.hours{position:relative;min-height:1.4em;display:grid;grid-template-columns:repeat(4,1fr);font-size:var(--ha-font-size-s,12px);color:var(--secondary-text-color);margin-top:4px}
    .shares{display:flex;gap:2px;height:20px;border-radius:6px;overflow:hidden;margin:4px 0 8px}.shares i{background:var(--c);min-width:2px}.kind{display:grid;grid-template-columns:12px minmax(0,1fr) auto;gap:10px;align-items:baseline;margin-top:14px;font-weight:500}.split{margin-top:16px}.with{display:flex;flex-wrap:wrap;align-items:baseline;gap:0 8px}.who{font-size:.85em}.split h4{margin:0 0 8px;font-size:inherit;font-weight:500}.split h4{display:flex;align-items:center;justify-content:space-between;gap:8px}.limit{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:14px;color:var(--secondary-text-color)}.limit .gear{margin:0 -12px 0 0}.gear{width:44px;height:44px;margin:-10px -12px -10px 0;display:grid;place-items:center;color:var(--secondary-text-color);flex:none}.check{margin-top:12px;padding:10px 12px 12px;border-radius:8px;background:var(--soft)}.check div{display:flex;flex-wrap:wrap;justify-content:space-between;gap:0 12px;padding:4px 0}.check ha-button{display:block;margin-top:8px}.checked{margin-top:8px}.checked a{color:inherit}.split .kind{margin-top:6px;font-weight:400;overflow-wrap:anywhere}.split .kind span:last-child{font-variant-numeric:tabular-nums}.kind::before{content:"";width:12px;height:12px;border-radius:3px;background:var(--c);align-self:center}.pager{display:grid;grid-template-columns:44px 1fr 44px;align-items:center;text-align:center;margin-bottom:8px;font-weight:500}.pager button{height:44px;text-align:center;font-size:24px;line-height:1}.pager button[disabled]{opacity:.3;cursor:default}
    .item.waits ha-state-icon{background:none;box-shadow:inset 0 0 0 2px var(--tile)}.rest{border-top:1px solid var(--divider-color);margin-top:12px;padding-top:12px}.rest h4{margin:0 0 10px;font-size:inherit;font-weight:500;color:var(--secondary-text-color)}.rest h4 span{font-weight:400}
    .idle{display:grid;grid-template-columns:repeat(auto-fill,minmax(62px,1fr));grid-auto-flow:dense;gap:12px 4px}.idle>button{display:flex;flex-direction:column;align-items:center;gap:4px;min-height:64px;text-align:center;font-size:var(--ha-font-size-s,12px);line-height:1.25}.idle>button>span{max-width:100%;overflow-wrap:break-word}.idle ha-state-icon,.idle ha-icon{width:44px;height:44px;flex:none}.idle [aria-expanded=true] ha-state-icon{background:var(--accent);color:var(--text-primary-color,#fff)}
    .twins{margin-top:16px;padding:4px 12px;border-radius:var(--ha-border-radius-lg,12px);border:1px solid var(--warn);background:color-mix(in srgb,var(--warn) 12%,transparent)}.twins>button{display:grid;grid-template-columns:auto minmax(0,1fr) 24px;gap:10px;align-items:center;width:100%;min-height:48px;line-height:1.35}.twins b{font-weight:500}.twins ha-icon{color:var(--secondary-text-color)}.twins p{margin:8px 0}.pair{display:flex}.pair ha-state-icon{width:32px;height:32px;--mdc-icon-size:20px;border-radius:50%;display:grid;place-items:center;color:var(--secondary-text-color);background:var(--card-background-color,#fff);border:1px solid var(--warn);box-sizing:border-box}.pair ha-state-icon+ha-state-icon{margin-left:-8px}.maybe{font-weight:500}
    .muted{margin-top:12px}.muted>button{display:grid;grid-template-columns:minmax(0,1fr) 24px;align-items:center;width:100%;min-height:44px;font-weight:500;color:var(--secondary-text-color)}.muted p{margin:0 0 8px}.back{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0 12px;padding:6px 0;line-height:1.35}.back>span{flex:1 1 130px}.back ha-button{width:auto;margin:0}
    .pics{margin:16px 0 12px}.pics ha-icon{color:var(--secondary-text-color);background:var(--soft)!important}.pics [aria-pressed=true] ha-icon{background:var(--accent)!important;color:var(--text-primary-color,#fff)}
    .idle .plus{color:var(--accent)}.idle ha-icon{border-radius:50%;display:grid;place-items:center;background:color-mix(in srgb,var(--accent) 16%,transparent)}.panel{grid-column:1/-1;border-radius:var(--ha-border-radius-lg,12px);background:var(--soft);padding:12px}.panel b{font-weight:500}.panel p{margin:2px 0 8px}.panel .parts{margin-left:0}
    .more{padding-bottom:12px}[hidden]{display:none!important}
    .parts{margin:0 0 4px 48px}.parts button,.found{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px;align-items:center;width:100%;min-height:44px;line-height:1.35;overflow-wrap:anywhere}.parts .on,.found .on{font-weight:500}.ways button{display:block;width:100%;min-height:56px;padding:10px 14px;margin-top:8px;border-radius:var(--ha-border-radius-lg,12px);background:var(--soft)}.ways .dim{display:block}.scroll{max-height:320px;overflow:auto;margin:8px 0 14px}.scroll.loads button{width:100%}
    .danger{background:#b3161b;color:#fff;margin:-16px;padding:16px;flex:1}.danger h3{font-size:24px;line-height:1.2}.danger ol{margin:16px 0;padding:0 0 0 24px;line-height:1.4}.danger li{padding:5px 0 5px 4px}.danger a{color:#fff;font-weight:700;white-space:nowrap}.danger .volts{display:flex;flex-wrap:wrap;gap:4px 18px;font-weight:600;font-variant-numeric:tabular-nums}.danger p.small{font-size:14px}.danger .mark{background:#fff;color:#8c1014;margin:-16px -16px 16px;padding:12px 16px;border-bottom:4px dashed #b3161b}.mark b{display:block;font-size:22px;line-height:1.3;letter-spacing:.04em}.danger .end{width:100%;min-height:44px;margin-top:8px;border-radius:9999px;background:#fff;color:#8c1014;font-weight:500;text-align:center}
    .tryit{display:flex;align-items:center;gap:8px;width:100%;min-height:44px;margin-top:10px;border-top:1px solid var(--divider-color);padding-top:4px;color:var(--accent);font-weight:500}.tryit ha-icon{--mdc-icon-size:20px;color:inherit}.tries{border-top:1px solid var(--divider-color);margin-top:12px;padding-top:12px}.tries b{font-weight:500}.tries p{margin:4px 0 6px}
    .row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px;padding:8px 0;width:100%;line-height:1.35}.row span:last-child{text-align:right}
    .bill .row{grid-template-columns:minmax(0,1fr) minmax(5.5em,auto) minmax(4em,auto);font-variant-numeric:tabular-nums}.bill .row>span:nth-child(n+2){text-align:right;white-space:nowrap}.bill .row>span:first-child{overflow-wrap:break-word}.bill.free .row{grid-template-columns:minmax(0,1fr) auto}
    .v{display:grid;grid-template-columns:24px minmax(0,1fr) auto;gap:12px;align-items:center;padding:12px 0;width:100%;font-variant-numeric:tabular-nums}.v b{font-weight:500}
    .v>span:nth-child(2){height:12px;border-radius:6px;background:var(--soft);position:relative}.v u{position:absolute;top:0;bottom:0;left:21.25%;width:57.5%;background:color-mix(in srgb,var(--primary-text-color) 16%,transparent)}.v s{position:absolute;top:-4px;bottom:-4px;left:50%;width:1px;background:var(--secondary-text-color)}.v i{position:absolute;width:18px;height:18px;border-radius:50%;top:-6px;margin-left:-12px;border:3px solid var(--card-background-color,#fff);background:var(--success-color,#43a047);transition:left .4s}.v.bad i{background:var(--bad)}
    .scale{position:relative;height:18px;margin:0 66px 0 36px;font-size:13px;color:var(--secondary-text-color)}.scale span{position:absolute;transform:translateX(-50%)}
    svg{display:block;width:100%}svg text{fill:var(--primary-text-color);font-size:14px;font-family:inherit}svg .d{fill:var(--secondary-text-color)}
    .daily{position:relative;display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:2px;height:104px;align-items:end}.daily i{--c:var(--buy);background:color-mix(in srgb,var(--c) 60%,transparent);border-radius:3px 3px 0 0;min-height:2px;display:flex;align-items:end;overflow:hidden}.daily .over{--c:var(--bad)}.daily .none{background:var(--soft)}.daily .here{background:color-mix(in srgb,var(--c) 38%,transparent)}.daily .here b{width:100%;background:var(--buy)}
    .daily u{position:absolute;left:0;right:0;border-top:1.5px dashed var(--secondary-text-color)}.daily u span{position:absolute;left:0;bottom:2px;font-size:var(--ha-font-size-s,12px);line-height:1.3;color:var(--secondary-text-color)}.daymarks{position:relative;height:20px;margin:2px 0 10px;font-size:var(--ha-font-size-s,12px);color:var(--secondary-text-color)}.daymarks span{position:absolute;transform:translateX(-50%);white-space:nowrap}.daymarks span:first-child{transform:none;left:0!important}
    h4{font-size:inherit;font-weight:500;margin:18px 0 6px}.row.top{border-top:1px solid var(--divider-color)}.wait{display:grid;grid-template-columns:24px minmax(0,1fr);gap:4px 10px;padding:12px}.wait ha-icon{color:var(--warn)!important}.wait.calm{background:var(--soft);border-color:transparent}.wait.calm ha-icon{color:var(--secondary-text-color)!important}.wait p{grid-column:1/-1;margin:0}
    .drove{display:flex;flex-wrap:wrap;gap:4px 16px}.drove button{display:flex;align-items:center;gap:8px;min-height:40px;line-height:1.25}.drove ha-state-icon{width:32px;height:32px;flex:none;--mdc-icon-size:20px;border-radius:50%;display:grid;place-items:center;color:var(--state-inactive-color,#9e9e9e);background:color-mix(in srgb,var(--state-inactive-color,#9e9e9e) 20%,transparent)}
    .tabs{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);margin-bottom:8px;border-radius:var(--ha-border-radius-lg,12px);background:var(--soft);overflow:hidden}.tabs button{min-height:40px;text-align:center;font-weight:500;border-radius:var(--ha-border-radius-lg,12px)}.tabs [aria-pressed=true]{background:var(--accent);color:var(--text-primary-color,#fff)}
    .turn{display:grid;grid-template-columns:44px minmax(0,1fr) 44px;align-items:center;text-align:center;margin:0 -8px 4px}.turn b{font-weight:500;font-size:16px;line-height:1.3}.turn button{height:44px;display:grid;place-items:center}.turn button:disabled{opacity:.3;cursor:default}
    .steps{display:flex;align-items:flex-end;gap:2px;height:88px}.steps button{flex:1;min-width:0;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:flex-end}.steps button:disabled{cursor:default}.steps i{width:100%;max-width:28px;border-radius:3px 3px 0 0;background:var(--buy);opacity:.55}.steps i.top,.steps button:hover i,.steps button:focus-visible i{opacity:1}.steps small{display:flex;justify-content:center;width:0;height:20px;line-height:20px;white-space:nowrap;font-size:var(--ha-font-size-s,12px);color:var(--secondary-text-color)}.best{margin:2px 0 6px;font-size:13px}
    .steps em{flex:none;width:8px;height:8px;margin-bottom:3px;border-radius:50%}.steps em.elec{background:var(--price)}.steps em.move{background:var(--move)}
    .changes{margin:10px 0 12px;border-radius:8px;background:var(--soft)}.changes>button{display:grid;grid-template-columns:24px minmax(0,1fr) 24px;gap:10px;align-items:center;width:100%;min-height:44px;padding:6px 12px;text-align:start}.changes b{font-weight:500}.changes ha-icon{color:var(--secondary-text-color)}.changes>div{padding:0 12px 8px}.changes .out{display:grid;grid-template-columns:24px minmax(0,1fr) auto;gap:10px;align-items:center;width:100%;min-height:44px;text-align:start;overflow-wrap:anywhere}.changes ha-state-icon{color:var(--secondary-text-color)}.changes p{margin:6px 0 4px}.was{display:grid;grid-template-columns:auto minmax(0,1fr);gap:0 12px;margin:0 0 8px;padding-left:9px;border-left:3px solid var(--price);overflow-wrap:anywhere}.was.move{border-color:var(--move)}.was b{min-width:3em}.was .dim{display:block}
    .goto{display:flex;align-items:center;gap:12px;width:calc(100% + 32px);min-height:56px;margin:16px -16px -16px;padding:10px 16px;box-sizing:border-box;border-top:1px solid var(--divider-color);text-align:start}.goto>span{flex:1;min-width:0}.goto b,.goto .dim{display:block}.goto b{font-weight:500;color:var(--accent)}.goto ha-icon{flex:none;color:var(--secondary-text-color)}.goto ha-icon:first-child{color:var(--accent)}.goto:hover{background:color-mix(in srgb,var(--accent) 8%,transparent)}.goto:focus-visible{outline-offset:-3px}
    .head{margin:0 0 8px;min-height:2.8em}.head b{font-size:20px;font-weight:500}.sum{font-weight:500;border-top:1px solid var(--divider-color)}
    .nights{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:3px;height:126px;margin-top:10px}.nights>div{display:flex;flex-direction:column;justify-content:flex-end;align-items:center;min-width:0}
    .nights u{display:flex;align-items:flex-end;justify-content:center;width:100%;max-width:30px;box-sizing:border-box;padding-bottom:4px;min-height:2px;background:color-mix(in srgb,var(--buy) 82%,#000);border-radius:4px 4px 0 0;color:#fff;text-decoration:none}.nights u.low{padding:0}
    .nights b{writing-mode:vertical-rl;transform:rotate(180deg);font-size:12px;line-height:14px;font-weight:500;white-space:nowrap}.nights span{font-size:11px;line-height:16px;color:var(--secondary-text-color)}.nights .arrow{margin-bottom:4px}@container (max-width:250px){.nights.many{gap:2px}.nights.many b{font-size:10px}}
    .arrow{display:block;width:10px;height:8px;fill:currentColor;flex:none}.ends{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:3px 6px;align-items:center;margin-top:10px;font-size:13px}.ends strong{font-weight:500;white-space:nowrap;text-align:end}.ends h4{grid-column:1/-1;margin:6px 0 0}
    .ttl{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:8px}.ttl h2{margin:0;min-width:0}.ttl .page{flex:none;display:grid;place-items:center;width:44px;height:44px;margin:-12px;border-radius:50%;color:var(--secondary-text-color);--mdc-icon-size:20px}.ttl .page:focus-visible{outline:2px solid var(--accent)}.ttl .tabs{margin:0;flex:none;grid-auto-columns:48px}.now{display:flex;justify-content:space-between;align-items:end;gap:12px;margin-bottom:16px;min-height:62px}.now .home{min-height:44px;padding:0 14px;border-radius:var(--ha-border-radius-lg,12px);background:var(--soft);font-weight:500}
    .tiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.tiles button{display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;background:var(--soft);border-radius:var(--ha-border-radius-lg,12px);padding:10px;font-variant-numeric:tabular-nums}.tiles [aria-pressed=true]{box-shadow:inset 0 0 0 2px var(--accent)}.tiles b{display:block;font-weight:500}.tiles .n{display:block;font-size:20px;white-space:nowrap}.tiles small{font-size:13px;margin-left:3px;color:var(--secondary-text-color)}.tiles .dim{display:block;font-size:var(--ha-font-size-s,12px)}.tiles svg{margin:6px 0 4px;height:34px}
    .tiles .top{display:flex;justify-content:space-between;gap:4px;height:26px}.tiles .top svg{flex:none;width:auto;height:auto;margin:0}.needle{fill:var(--primary-text-color)}.dials{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:4px 0 12px}.dials button{display:flex;flex-direction:column;align-items:center;gap:4px;min-height:44px;line-height:1.35;white-space:nowrap;color:var(--secondary-text-color)}.dials b{font-weight:500;color:var(--primary-text-color)}.dials svg{flex:none;width:auto;height:auto;margin:0}
    .two{display:grid;grid-template-columns:minmax(0,1fr);gap:0 32px}.two h3,.pick{font-size:14px;margin:22px 0 6px;display:flex;justify-content:space-between;gap:12px}.pick{align-items:center;flex-wrap:wrap;gap:4px 12px;margin-bottom:10px}.pick .tabs{margin:0;grid-auto-columns:auto}.pick .tabs button{padding:0 14px}.pick .read{margin-left:auto}.two h3 span,.pick span{font-weight:400;color:var(--secondary-text-color);text-align:right;font-variant-numeric:tabular-nums}.plot{position:relative}.plot text{font-size:12px;fill:var(--secondary-text-color);paint-order:stroke;stroke:var(--ha-card-background,var(--card-background-color,#fff));stroke-width:3px;stroke-linejoin:round}.plot text.s{fill:var(--primary-text-color);font-weight:500}.plot text.bare{stroke:none}.plot svg{overflow:visible}.day{touch-action:pan-y;cursor:crosshair}
    .week{position:absolute;inset:0 0 0 28px;display:grid;grid-template-columns:repeat(7,1fr)}.week button{border-radius:8px}.key{display:flex;flex-wrap:wrap;gap:4px 16px;margin-top:8px;font-size:var(--ha-font-size-s,12px);color:var(--secondary-text-color)}.key i{display:inline-block;margin-right:6px;vertical-align:middle;background:var(--buy)}
    .house{margin-top:14px;padding:10px 12px;border-radius:var(--ha-border-radius-lg,12px);background:var(--soft);line-height:1.35}.house b,.house span{display:block}.house b{font-size:20px;font-weight:500}.guide{margin:0 0 14px;padding-bottom:12px;border-bottom:1px solid var(--divider-color);line-height:1.45}.guide h4{margin:12px 0 4px}.guide h4:first-child{margin-top:4px}.guide table{width:100%;font-size:inherit;border-collapse:collapse;margin:8px 0}.guide caption{text-align:start;font-weight:500;padding-bottom:4px}.guide th,.guide td{padding:6px 0;vertical-align:top;text-align:start;border-top:1px solid var(--divider-color)}.guide th{width:36%;padding-inline-end:12px;font-weight:500}.guide th span{display:block;font-weight:400}.guide .on th{color:var(--accent)}.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(96px,1fr));gap:8px;margin-top:14px}.facts .house{margin-top:0}.facts b{white-space:nowrap}.facts b small{font-size:12px;font-weight:400;margin-left:3px}
    .verdict{display:grid;grid-template-columns:36px minmax(0,1fr);gap:12px;align-items:center;margin-top:14px;padding:10px 12px;border-radius:var(--ha-border-radius-lg,12px);background:var(--soft);line-height:1.35}.verdict b{font-weight:500;display:block}.verdict ha-icon{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;--mdc-icon-size:22px;color:var(--c);background:color-mix(in srgb,var(--c) 20%,transparent)}
    .plot .axis{display:flex;justify-content:space-between;gap:12px;min-height:18px;margin:10px 0 4px;font-size:var(--ha-font-size-s,12px);color:var(--secondary-text-color)}.plot .axis .read{color:var(--primary-text-color);font-weight:500;text-align:right;font-variant-numeric:tabular-nums}.plot .under{text-align:center;font-size:var(--ha-font-size-s,12px);color:var(--secondary-text-color)}.ring{fill:none;stroke:var(--primary-text-color);stroke-width:2}
    @container (min-width:640px){.two{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.two h3{min-height:40px;margin-bottom:10px;align-items:center}}@container (max-width:250px){.tiles{grid-template-columns:minmax(0,1fr)}}
    .hour{display:block;width:100%;margin-top:18px;padding-top:16px;border-top:1px solid var(--divider-color)}.hour>span{display:flex;justify-content:space-between;gap:10px}.hour b{font-weight:500}.hour p{margin-top:10px}.fill{display:block;position:relative;height:24px;margin-top:24px;border-radius:6px;background:var(--soft);--c:var(--buy)}.warning .fill{--c:var(--warn)}.new_peak .fill{--c:var(--bad)}.fill i{position:absolute;inset:0 auto 0 0;border-radius:6px;background:var(--c);transition:width .4s}.fill i.f{opacity:.38}.fill u{position:absolute;top:-5px;bottom:-5px;width:2px;border-radius:1px;background:var(--primary-text-color)}.fill u span{position:absolute;bottom:100%;white-space:nowrap;font-size:var(--ha-font-size-s,12px);line-height:1.2;color:var(--secondary-text-color)}
    .warning p b{color:color-mix(in srgb,var(--warn) 62%,#3a2000)}:host(.dark) .warning p b{color:var(--warn)}.new_peak p b{color:var(--bad)}.hour>.pill{display:inline-flex;justify-content:flex-start;gap:5px;align-items:center;margin-top:10px;padding:3px 10px 3px 7px;border-radius:12px;background:var(--soft);font-size:var(--ha-font-size-s,12px)}.pill ha-icon,.boxes ha-icon{--mdc-icon-size:16px;display:inline-block;width:16px;height:16px;flex:none}
    .fee{border-top:1px solid var(--divider-color);margin-top:8px;padding-top:12px}.fee h4{margin:0 0 4px;color:var(--secondary-text-color)}.fee>p:nth-of-type(1){margin-top:4px}.five{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:8px 10px;align-items:center;margin-top:14px;font-variant-numeric:tabular-nums}.five div{height:10px;border-radius:5px;overflow:hidden;background:var(--soft);display:flex}.five i{background:var(--buy)}.five i+i{background:var(--warn)}
    .boxes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:14px}.boxes div{background:var(--soft);border-radius:12px;padding:10px;min-width:0;border:2px solid transparent}.boxes div:last-child{border-color:var(--warn)}.boxes b{display:block;font-size:18px;font-weight:400;white-space:nowrap}.boxes small{display:block;font-size:var(--ha-font-size-s,12px);line-height:1.35;color:var(--secondary-text-color)}
    .lead{margin-bottom:12px}.lead p{margin:4px 0 0}.lead p::first-letter{text-transform:uppercase}.prices{touch-action:pan-y;position:relative;display:flex;align-items:stretch;height:112px}.prices button,.prices>span{flex:1;min-width:0;display:flex;align-items:flex-end;padding:0 .6px}.prices i{width:100%;border-radius:2px 2px 0 0;background:var(--price);opacity:.38}.prices .cheap i,.prices [aria-pressed=true] i{opacity:1}.prices .cheap{box-shadow:0 3px 0 var(--primary-text-color)}.prices u{position:absolute;top:-16px;bottom:0;border-left:1px dashed var(--secondary-text-color)}.when{position:relative;height:18px;font-size:var(--ha-font-size-s,12px);line-height:16px;color:var(--secondary-text-color)}.when span{position:absolute;padding-left:5px}.when span:first-child{padding:0}.ahead .daymarks{margin-top:8px}
    .saving{margin-top:12px;padding:12px;border-radius:var(--ha-border-radius-lg,12px);background:var(--soft);line-height:1.4}.saving b{display:block;font-weight:500}.used h4{display:flex;justify-content:space-between;gap:12px;margin:18px 0 8px}.used h4 .dim{font-weight:400}.used .prices{height:56px}.used i{background:var(--buy);opacity:.7}.pricenow{margin-top:14px;width:100%}.pricenow>span:last-child{display:flex;align-items:center;gap:6px;white-space:nowrap}.pricenow b{font-weight:500}.pricenow ha-icon{--mdc-icon-size:20px;color:var(--secondary-text-color)}
    .status{display:grid;grid-template-columns:40px minmax(0,1fr);gap:12px;align-items:center;margin-bottom:14px;line-height:1.35;--c:var(--success-color,#43a047)}.status.warn{--c:var(--warn)}.status.alert{--c:var(--bad)}.status b{display:block;font-size:20px;font-weight:500;line-height:1.3}.status ha-icon,.quad ha-icon{display:grid;place-items:center;border-radius:50%;color:var(--c);background:color-mix(in srgb,var(--c) 20%,transparent);width:40px;height:40px;--mdc-icon-size:24px}.quad{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.quad button{display:flex;flex-direction:column;justify-content:flex-start;align-items:stretch;background:var(--soft);border-radius:var(--ha-border-radius-lg,12px);padding:12px;min-width:0;text-align:left;overflow-wrap:anywhere}.quad ha-icon{width:32px;height:32px;--mdc-icon-size:18px;flex:none}.quad .k{display:flex;align-items:center;gap:8px;margin-bottom:6px;color:var(--secondary-text-color)}.quad b{display:block;font-size:22px;font-weight:400;line-height:1.25;font-variant-numeric:tabular-nums}.quad small{display:block;font-size:var(--ha-font-size-s,12px);line-height:1.35;color:var(--secondary-text-color)}@container (max-width:250px){.quad{grid-template-columns:minmax(0,1fr)}}.newone{display:flex;justify-content:space-between;align-items:center;gap:12px;width:100%;margin-top:14px;padding-top:12px;border-top:1px solid var(--divider-color)}.newone ha-icon{color:var(--secondary-text-color)}
    .twelve{display:flex;align-items:flex-end;gap:3px;margin-top:22px}.twelve span{flex:1;min-width:0;text-align:center;font-size:11px;color:var(--secondary-text-color);position:relative}.twelve i{display:block;background:var(--buy);border-radius:3px 3px 0 0;margin-bottom:4px}.twelve .top i{background:var(--warn)}
    .tell{display:grid;grid-template-columns:24px minmax(0,1fr);gap:10px;margin-top:16px;padding:12px;border-radius:12px;background:var(--soft);line-height:1.4}.tell.sim{font-style:italic;color:var(--secondary-text-color)}
    @container (max-width:290px){.boxes{grid-template-columns:minmax(0,1fr)}.five{grid-template-columns:minmax(0,1fr) auto}.five div{grid-column:1/-1;margin-bottom:4px}}
    @media(hover:hover){.chips button:hover,.rail button:hover{background:color-mix(in srgb,var(--primary-text-color) 14%,transparent)}}.chips button:active,.rail button:active,.item:active,.idle>button:active,.loads button:active{opacity:.7}
    /* On a narrow card the energy goes under the name. On a half card the four times do not fit on one line */
    @container (max-width:250px){.tabs.four{grid-auto-flow:row;grid-template-columns:repeat(2,minmax(0,1fr))}}
    @container (max-width:290px){.was{grid-template-columns:minmax(0,1fr)}.bill .row{grid-template-columns:minmax(0,1fr) auto;gap:0 12px}.bill .row>span:nth-child(2){grid-area:2/1;text-align:left}.bill .row>span:nth-child(3){grid-area:1/2}}
    @container (max-width:240px){.row{grid-template-columns:minmax(0,1fr);gap:2px;overflow-wrap:anywhere}.row span:last-child{text-align:left}.split .kind{gap:6px}}
    @container (max-width:240px){.v{grid-template-columns:minmax(0,1fr) auto;gap:12px;padding:8px 0 14px}.v>span:nth-child(2){grid-row:2;grid-column:1/-1}.scale{margin:0}.big{font-size:32px}.phase em{display:block;margin:0}}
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
  /** The meter of a device: a taught appliance is a device behind its meter. */
  const meterOf = (hass, device) => (device ? hass.devices?.[device]?.via_device_id || device : mainMeter(hass));
  const ofKind = (hass, key) => Object.keys(hass.entities || {}).filter((id) => {
    const e = hass.entities[id];
    return e.platform === DOMAIN && e.translation_key === key && !hass.states[id]?.attributes.background;
  });

  class Base extends HTMLElement {
    static key = "";
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this.shadowRoot.addEventListener("click", (ev) => {
        const act = ev.target.closest?.("[data-h]");
        if (act) { this.feel("light"); return this.act(act.dataset.h); }
        const id = ev.target.closest?.("[data-e]")?.dataset.e;
        if (id) this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: id }, bubbles: true, composed: true }));
      });
    }
    act() {}
    /** The Home Assistant app vibrates the phone for this event, as with its own cards. */
    feel(kind) { this.dispatchEvent(new CustomEvent("haptic", { detail: kind, bubbles: true, composed: true })); }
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
        computeHelper: (s) => (s.help ? t(s.help) : undefined),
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
      const device = meterOf(hass, this._config.device);
      this.e = device ? entitiesOf(hass, device) : {};
      const ids = this.watch();
      const seen = [Math.floor(Date.now() / 300000), device, this.also(), hass.locale, hass.themes?.darkMode, ...ids, ...ids.map((id) => hass.states[id])];
      if (this._seen?.length === seen.length && seen.every((v, i) => v === this._seen[i])) return;
      this._seen = seen;
      this.classList.toggle("dark", !!hass.themes?.darkMode);
      this.paint();
    }
    get hass() { return this._hass; }
    extra() { return []; }
    /** What else than states makes the card paint again. */
    also() { return ""; }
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
    perKwh(value, digits = 1, unit = "/kWh") {
      const minor = { EUR: "c", SEK: "öre", NOK: "øre", DKK: "øre" }[this.currency()];
      return minor ? `${this.fmt(value * 100, digits)} ${minor}${unit}` : `${this.fmt(value, digits + 2)} ${this.currency()}${unit}`;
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
    clockText(hour) { return this.timeText(hour, 0); }
    hourOnly(hour) { return this.timeText(hour, 0, {}); }
    timeText(hour, minute, minutes = { minute: "2-digit" }) {
      const l = this._hass.locale || {}, h12 = { 12: true, 24: false }[l.time_format];
      return new Intl.DateTimeFormat(l.time_format === "system" ? undefined : l.language, { hour: "numeric", ...minutes, timeZone: "UTC", ...(h12 === undefined ? {} : { hour12: h12 }) }).format(Date.UTC(2026, 0, 1, hour % 24, minute));
    }
    dateText(ms, year = false) {
      const p = this.local(ms), l = this._hass.locale || {}, two = (n) => String(n).padStart(2, "0");
      if (l.date_format === "DMY") return `${p.day}/${p.month}${year ? `/${p.year}` : ""}`;
      if (l.date_format === "MDY") return `${p.month}/${p.day}${year ? `/${p.year}` : ""}`;
      if (l.date_format === "YMD") return `${p.year}-${two(p.month)}-${two(p.day)}`;
      return new Intl.DateTimeFormat(l.date_format === "system" ? undefined : l.language, { day: "numeric", month: "numeric", ...(year ? { year: "numeric" } : {}), timeZone: this.zone() }).format(ms);
    }
    /** Statistics, asked again every five minutes. Undefined while loading, null after an error. */
    stats(name, start, end, period, ids, types) {
      return this.ask(name, [start, end, period, ids], {
        type: "recorder/statistics_during_period", start_time: new Date(start).toISOString(), ...(end ? { end_time: new Date(end).toISOString() } : {}),
        period, statistic_ids: ids, types, units: { energy: "kWh", power: "W", temperature: this.degrees() },
      });
    }
    ask(name, what, message, every = 300000) {
      const key = JSON.stringify(what), age = Math.floor(Date.now() / every);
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
        this._hass.callWS(message).then(done, () => done(null));
      }
      return slot.data;
    }
    /** What the network company charges: the price now and the tax for a kilowatt-hour, and the monthly fee. */
    transfer() {
      const now = this.num(this.e.transfer_price), a = this._hass.states[this.e.transfer_price]?.attributes || {};
      return now === null ? null : { now, kind: a.kind, company: String(a.company || ""), tax: Number(a.electricity_tax) || 0, month: Number(a.month_fee) || 0, checked: Date.parse(`${a.price_checked}T12:00:00Z`) || null, list: String(a.price_list || "") };
    }
    /** A price or a sum in its parts: electricity, transfer and tax. */
    split(title, { elec, move, tax, fee = 0, power = 0 }, text, who = { sElec: this._hass.states[this.e.price]?.attributes.company, sMove: this.transfer()?.company }) {
      const parts = [["sElec", elec, "var(--price)"], ["sMove", move, "var(--move)"], ["sTax", tax, "var(--state-inactive-color,#9e9e9e)"], ["monthFees", fee, "var(--fee)"], ["powerFee", power, "var(--warn)"]].filter(([k, v]) => !["sTax", "monthFees", "powerFee"].includes(k) || v > 0);
      const sum = parts.reduce((a, [, v]) => a + Math.max(0, v), 0) || 1;
      return `<div class="split"><h4>${title}</h4><div class="shares" aria-hidden="true">${parts.filter(([, v]) => v > 0).map(([, v, c]) => `<i style="--c:${c};flex:${(100 * v) / sum}"></i>`).join("")}</div>${parts.map(([k, v, c]) => `<div class="kind" style="--c:${c}"><span class="with"><span>${this.t(k)}</span>${who[k] ? `<small class="dim who">${esc(who[k])}</small>` : ""}</span><span>${esc(text(v))}</span></div>`).join("")}</div>`;
    }
    slots() { return this._hass.states[this.e.price]?.attributes.slots || []; }
    /** Bought energy and price of a day in five-minute steps, and the energy of other sensors. */
    day(offset, others = [], name = "day") {
      const main = this.e.energy_import || this.e.power_import;
      const start = this.midnight(offset), end = offset < 0 ? this.midnight(offset + 1) : null;
      const data = this.stats(name, start, end, "5minute", [main, this.e.price, this.e.transfer_price, ...others].filter(Boolean), ["change", "mean"]);
      if (!data) return data;
      const means = (id) => new Map((data[id] || []).map((r) => [r.start, r.mean])), prices = means(this.e.price), moves = means(this.e.transfer_price), slots = this.slots();
      const priceAt = (t) => {
        if (prices.has(t)) return prices.get(t);
        for (let i = slots.length - 1; i >= 0; i--) if (slots[i][0] <= t) return t < (slots[i + 1]?.[0] ?? slots[i][0] + 3600000) ? slots[i][1] : null;
        return null;
      };
      const rows = (id) => (data[id] || []).map((r) => ({ t: r.start, kwh: id === this.e.power_import ? r.mean / 12000 : Math.max(0, r.change || 0), price: priceAt(r.start), move: moves.get(r.start) ?? null }));
      return { main: rows(main), others: Object.fromEntries(others.map((id) => [id, rows(id)])) };
    }
    /** What a kilowatt-hour costs around the clock. A fixed price is today's price, others are averages of what has been paid. */
    average(data) {
      const now = this.num(this.e.price), move = this.num(this.e.transfer_price), mean = (list) => (list.length ? list.reduce((a, b) => a + b) / list.length : null);
      const rows = (id) => (data[id] || []).filter((r) => r.mean !== null);
      const moves = new Map(rows(this.e.transfer_price).map((r) => [r.start, r.mean])), moved = move === null ? 0 : mean([...moves.values()]) ?? move;
      if (now !== null && /fixed$/.test(this._hass.states[this.e.price]?.attributes.origin || "")) return now - (move ?? 0) + moved;
      // Hours before the transfer price was added would make the average too low
      const paid = mean(rows(this.e.price).filter((r) => move === null || moves.has(r.start)).map((r) => r.mean));
      return paid ?? now;
    }
    /** The unit of temperatures in Home Assistant. */
    degrees() { return this._hass.config.unit_system?.temperature || "°C"; }
    waiting(data) { this._wait = true; return `<p class="dim">${this.t(data === null ? "failed" : "loading")}</p>`; }
    /** Number of an entity, or null. Power is always in watts. */
    num(id) {
      const s = id && this._hass.states[id];
      if (!s || s.state === "" || !Number.isFinite(Number(s.state))) return null;
      return Number(s.state) * ({ kW: 1000, MW: 1e6 }[s.attributes.unit_of_measurement] || 1);
    }
    nameOf(id) {
      const s = this._hass.states[id];
      return s?.attributes.appliance || s?.attributes.friendly_name || id;
    }
    /** Appliances that the user has taught, unless the card lists its own sensors. */
    chosen(kind = "power") { return this._config.entities?.length ? this._config.entities : ofKind(this._hass, `appliance_${kind}`); }
    guessed(id) { return !!this._hass.states[id]?.attributes.estimated; }
    /** Small powers in watts, others in kilowatts. */
    watt(w) { return Math.abs(w) < 1000 ? `${this.fmt(w, 0)} W` : `${this.fmt(w / 1000)} kW`; }
    kw(id, w, digits = 2) { if (Math.abs(w) < 1000) return this.guessed(id) ? this.t("about", { a: this.watt(w) }) : this.watt(w); return this.guessed(id) ? this.t("about", { a: `${this.fmt(w / 1000)} kW` }) : `${this.fmt(w / 1000, digits)} kW`; }
    three(key) { return PHASES.map((_, n) => this.num(this.e[`${key}_l${n + 1}`])); }
    paint() {
      const title = this._config.title || this.t(this.constructor.key), bare = this.bare();
      let body;
      this._wait = false;
      if (!Object.keys(this.e).length) body = `<p>${this.t("noMeter")}</p>`;
      else body = this.body();
      // A new ha-card is empty until its own first update. Keep the old one, or the page jumps when the card shrinks for a moment
      let card = this.shadowRoot.querySelector("ha-card");
      if (!card) {
        this.shadowRoot.innerHTML = `<style>${CSS}</style><ha-card></ha-card>`;
        card = this.shadowRoot.querySelector("ha-card");
        this.remember(card);
      }
      // Without data every card would be one line high, and a phone at the end of the page would be thrown far up
      this._gap = this._wait || this.num(this.e.power_import) === null;
      this.hold(card);
      card.innerHTML = `${bare || this.constructor.ownTitle ? "" : this.corner() ? `<div class="ttl"><h2>${esc(title)}</h2>${this.corner()}</div>` : `<h2>${esc(title)}</h2>`}${body}`;
      for (const icon of this.shadowRoot.querySelectorAll("ha-state-icon")) {
        icon.hass = this._hass;
        icon.stateObj = this._hass.states[icon.dataset.i];
        if (icon.dataset.icon) icon.icon = icon.dataset.icon;
      }
      this.after?.();
    }
    /** Safari cuts the scroll position at once if the page is shorter for a moment, and the page then jumps up.
     * So the card keeps its height until the new content and the icons in it are drawn. */
    hold(card) {
      const tall = Math.ceil(card.getBoundingClientRect().height) || this._tall, turn = (this._turn = {});
      if (this._gap && this._tall) { this._held = false; card.style.minHeight = `${this._tall}px`; return; }
      if (tall) card.style.minHeight = `${tall}px`;
      this._held = true;
      const free = () => { if (this._turn === turn) { this._held = false; card.style.minHeight = ""; this._measure(); } };
      requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(free, 100)));
    }
    /** Keep the last whole height, also for the next visit, when the history is still loading. */
    remember(card) {
      const key = `sahkotaulu-height:${this.constructor.key}:${window.innerWidth}`;
      try { this._tall = Number(localStorage.getItem(key)) || 0; } catch { this._tall = 0; }
      this._measure = () => {
        const tall = card.offsetHeight;
        if (this._gap || this._held || !tall || tall === this._tall) return;
        this._tall = tall;
        try { localStorage.setItem(key, tall); } catch { /* the browser keeps nothing */ }
      };
      new ResizeObserver(this._measure).observe(card);
    }
    /** Current against the main fuse: green, near the limit from 80 % and red over the fuse, up to 120 %. */
    gauge(amps, fuse, W) {
      const w = W * 0.17, r = (W - w) / 2, c = W / 2, hub = W * 0.055, most = 1.2, at = (share, far = r) => `${(c - far * Math.cos(Math.PI * share)).toFixed(2)} ${(c - far * Math.sin(Math.PI * share)).toFixed(2)}`;
      const arc = (a, b, colour) => `<path d="M${at(a)}A${r} ${r} 0 0 1 ${at(b)}" fill="none" style="stroke:${colour};stroke-width:${w}"/>`, near = NEAR / most, full = 1 / most, gap = 0.012;
      const now = Math.min(1, amps / fuse / most), x = Math.sin(Math.PI * now) * hub, y = Math.cos(Math.PI * now) * hub;
      return `<svg width="${W}" height="${c + hub + 1}" viewBox="0 0 ${W} ${c + hub + 1}" aria-hidden="true">${arc(0, near - gap, "var(--success-color,#43a047)")}${arc(near + gap, full - gap, "var(--warn)")}${arc(full + gap, 1, "var(--bad)")}<path class="needle" d="M${at(now, r)}L${c + x} ${c - y}L${c - x} ${c + y}Z"/><circle class="needle" cx="${c}" cy="${c}" r="${hub * 1.15}"/></svg>`;
    }
    alarm() { return this.isOn("neutral_fault"); }
    danger(volts, trial = false) {
      // A number typed for this card goes first. The company is named only with its own number.
      const known = this._hass.states[this.e.neutral_fault]?.attributes || {}, digits = (s) => String(s || "").replace(/[^\d+]/g, "");
      const typed = String(this._config.phone || "").trim(), phone = typed || known.fault_service_number || "", dial = digits(phone);
      const company = !typed || digits(typed) === digits(known.fault_service_number) ? known.grid_company : "";
      const call = [company && esc(company), dial && (trial ? esc(phone) : `<a href="tel:${dial}">${esc(phone)}</a>`)].filter(Boolean).join(", ");
      const steps = [this.t("n1"), this.t("n2"), `${this.t("n3")}${call ? `: ${call}` : ""}${dial ? "" : "."}`, this.t("n4"), this.t("n5")];
      if (trial) {
        const phones = this.t(this._try.failed ? "trialFailed" : this._try.sent ? "trialPhone" : "trialNoPhone");
        return `<div class="danger"><div class="mark" role="status"><b>${this.t("trialMark")}</b>${this.t("trialCard")} ${phones}</div><p>${this.t("trialSays")}</p><h3>${this.t("neutral")}</h3><p>${this.t("neutralWhy")}</p><ol>${steps.map((s) => `<li>${s}</li>`).join("")}</ol><p class="small">${this.t("neutralNote")}</p><button class="end" data-h="end">${this.t("tryEnd")}</button></div>`;
      }
      return `<div class="danger" role="alert"><h3>${this.t("neutral")}</h3><p>${this.t("neutralWhy")}</p><ol>${steps.map((s) => `<li>${s}</li>`).join("")}</ol><div class="volts">${volts.map((v, n) => `<span>${PHASES[n]} ${v === null ? "–" : `${this.fmt(v, 0)} V`}</span>`).join("")}</div><p class="small">${this.t("neutralNote")}</p></div>`;
    }
    /** Whether the price is known to stay the same. A price sensor may change without telling it. */
    steady(hours = this.ahead()) { return hours.length ? hours.length > 1 && hours.every((h) => h[1] === hours[0][1]) : this._hass.states[this.e.price]?.attributes.origin !== "sensor"; }
    /** The hours from now on that have a known price, as [start, price]. */
    ahead() {
      const hours = new Map(), now = Date.now();
      for (const [t, p] of this.slots()) {
        const h = Math.floor(t / 3600000) * 3600000;
        if (h + 3600000 > now) hours.set(h, [...(hours.get(h) || []), p]);
      }
      return [...hours].sort((a, b) => a[0] - b[0]).map(([t, p]) => [t, p.reduce((a, b) => a + b) / p.length]);
    }
    /** The cheapest hours in a row, their price, and the price of as many hours from now. Null when the price stays the same. */
    cheapest(hours = this.ahead()) {
      const n = Math.min(12, Math.max(1, Math.round(this._config.hours) || 3)), mean = (i) => hours.slice(i, i + n).reduce((a, h) => a + h[1], 0) / n;
      if (hours.length <= n || this.steady(hours)) return null;
      let best = null;
      for (let i = 0; i + n <= hours.length; i++) {
        if (hours[i + n - 1][0] - hours[i][0] !== (n - 1) * 3600000) continue;
        const price = mean(i);
        if (!best || price < best.price - 1e-9) best = { price, start: hours[i][0], n };
      }
      return best && { ...best, now: best.start <= Date.now(), instead: mean(0) };
    }
    /** The cheapest time as text, for example "Klo 2–5". */
    period({ start, n }) { const from = this.local(start).hour; return this.t("fromTo", { a: this.hourOnly(from), b: this.hourOnly(from + n) }); }
    fuse() { return Number(this._hass.states[this.e.free_current]?.attributes.main_fuse) || null; }
    /** The body fills the card, without the title. */
    bare() { return false; }
    /** What is beside the title. */
    corner() { return ""; }
    isOn(key) { return this._hass.states[this.e[key]]?.state === "on"; }
    basis() { return this._hass.states[this.e.free_current]?.attributes.basis; }
    names(list) { return list.length > 1 ? `${list.slice(0, -1).join(", ")} ${this.t("and")} ${list[list.length - 1]}` : list[0]; }
    /** One phase as a strip where a cell is an ampere (more on big fuses). */
    strip(n, now, add, fuse, tag, link = "", sells = false, text = null) {
      const sum = (now ?? 0) + add, over = sum > fuse, near = !over && sum >= NEAR * fuse, w = (a) => Math.min(100, Math.max(0, (a / fuse) * 100));
      const word = over ? "overWord" : near ? "near" : sells ? "sells" : null;
      return `<${tag} class="phase ${over ? "over" : near ? "near" : ""} ${sells ? "sells" : ""}" ${link}><span>${PHASES[n]}${word ? `<em>${this.t(word)}</em>` : ""}</span><span><b>${text ?? (now === null ? "–" : `${this.fmt(sum)} A`)}</b></span><span class="strip" style="--n:${fuse / Math.ceil(fuse / 35)};--edge:${now > NEAR * fuse ? ((NEAR * fuse) / now) * 100 : 100}%"><i style="width:${w(now ?? 0)}%"></i>${add > 0 ? `<i class="add" style="left:${w(now ?? 0)}%;width:${w(sum) - w(now ?? 0)}%"></i>` : ""}</span></${tag}>`;
    }
    unavailable() { return this.num(this.e.power_import) === null; }
    /** The running hour and the terms of the power fee, when the fee or its simulation is on. */
    power() {
      const h = this._hass.states[this.e.hour_forecast]?.attributes, b = this._hass.states[this.e.power_fee]?.attributes;
      return h?.active_real_ceiling_kw > 0 && b?.aggregation_rule ? { h, b, sim: !!b.shadow_mode } : null;
    }
    perKw(price) { return this.t("perKw", { a: this.money(price) }); }
    monthly(value) { return this.t("perMonth", { a: this.money(value) }); }
    /** How much an hour of so many kilowatts raises the fee of this month. */
    costOf(kw, { h, b }) {
      const tops = (b.top_hours || []).map((t) => t.weighted_kw), third = b.aggregation_rule === "top_3_monthly";
      const fee = (list) => Math.max(0, (third ? [...list].sort((x, y) => y - x)[2] ?? 0 : Math.max(0, ...list)) - h.threshold_kw) * b.unit_price_eur_kw;
      return fee([...tops, kw * (h.night_discount_active ? h.night_weight : 1)]) - fee(tops);
    }
  }

  class Board extends Base {
    static key = "board";
    static schema(t) {
      return [
        { name: "entities", selector: { entity: { multiple: true, filter: [{ domain: ["switch", "light", "climate"] }, { domain: "sensor", device_class: "power" }] } } },
        { name: "show_power_fee_bar", help: "barHow", selector: { select: { mode: "dropdown", options: ["auto", "always", "compact", "none"].map((value) => ({ value, label: t(`bar_${value}`) })) } } },
      ];
    }
    extra() { return this.chosen(); }
    /** The running hour against the ceiling: what has been used, and where the hour is heading. */
    hour() {
      const mode = this._config.show_power_fee_bar || "auto", fee = this.power(), f = this.num(this.e.hour_forecast), a = this._hass.states[this.e.hour_forecast]?.attributes || {};
      if (mode === "none" || f === null || (mode !== "always" && !fee)) return "";
      const gone = Date.now() % 3600000, most = fee ? fee.h.active_real_ceiling_kw : Number(a.limit) / 1000, forecast = f / 1000;
      if (!(most > 0)) return "";
      const used = fee?.h.accumulated_kwh ?? Math.min(forecast, ((a.average_so_far ?? f) * gone) / 3.6e9);
      const level = used > most ? "new_peak" : forecast > most ? "warning" : "ok", link = `data-e="${esc(this.e.hour_forecast)}"`, n = (v) => this.fmt(v);
      if (mode === "compact" && level === "ok") return `<button class="hour" ${link}>${this.t("hourLine", { a: n(forecast), b: n(most) })}</button>`;
      const extra = fee?.h.forecast_extra_cost_eur || 0, locked = fee?.h.locked_extra_cost_eur || 0, cut = fee?.h.required_reduction_kw ?? Math.max(0, ((forecast - most) * 3600000) / Math.max(30000, 3600000 - gone)), long = fee?.b.aggregation_rule === "rolling_12_months_max" && extra >= 0.005 ? ` ${this.t("yearLong")}` : "";
      const text = level === "ok" ? `${this.t("hourUsed", { a: n(used), b: n(forecast) })}${extra >= 0.005 ? ` ${this.t("feeRises", { a: this.monthly(extra) })}` : ""}`
        : level === "warning" ? `<b>${extra >= 0.005 ? this.t("willRise", { a: n(forecast), b: this.monthly(extra) }) : this.t("willCross", { a: n(forecast) })}</b>${cut >= 0.05 ? ` ${this.t("cutBy", { a: n(cut), m: Math.ceil((3600000 - gone) / 60000) })}` : ""}${long}`
          : `<b>${locked >= 0.005 ? this.t("crossedBy", { a: this.monthly(locked) }) : this.t("crossed")}</b>${extra - locked >= 0.005 ? ` ${this.t("crossing", { a: this.monthly(extra) })}` : ""}${long}`;
      const top = Math.max(most * 1.25, forecast * 1.1, 12), w = (v) => `${Math.min(100, (v / top) * 100).toFixed(1)}%`, from = this.local(Date.now() - gone).hour;
      const night = fee?.h.night_discount_active ? `<span class="pill"><ha-icon icon="mdi:weather-night"></ha-icon>${this.t("nightShare", { a: n(forecast), b: n(fee.h.forecast_weighted_kw) })}</span>` : "";
      return `<button class="hour ${level}" ${link}><span><b>${this.t("hourNow")}</b><span class="dim">${esc(`${this.clockText(from)}–${this.clockText(from + 1)}`)}${fee?.sim ? `, ${this.t("simulation")}` : ""}</span></span><span class="fill"><i class="f" style="width:${w(forecast)}"></i><i style="width:${w(used)}"></i><u style="left:${w(most)}"><span style="transform:translateX(-${w(most)})">${this.t("ceilingMark", { a: n(most) })}</span></u></span><p>${text}</p>${night}</button>`;
    }
    /** The reader's own page. Meters that are only entities have none. */
    corner() {
      const url = this._hass.devices?.[meterOf(this._hass, this._config.device)]?.configuration_url;
      return /^https?:\/\//.test(url || "") ? `<a class="page" href="${esc(url)}" target="_blank" rel="noreferrer" title="${esc(this.t("readerPage"))}" aria-label="${esc(this.t("readerPage"))}"><ha-icon icon="mdi:open-in-new"></ha-icon></a>` : "";
    }
    body() {
      const bought = this.num(this.e.power_import), sold = this.num(this.e.power_export);
      if (bought === null) return `<p>${this.t("noData")}</p>`;
      const selling = sold > 0, fuse = this.fuse(), amps = this.three("current"), watts = this.three("power"), free = this.three("free_current");
      const known = fuse && this.e.current_l1, basis = this.basis();
      const n = free.includes(null) ? -1 : free.indexOf(Math.min(...free));
      const over = known ? PHASES.filter((_, k) => amps[k] !== null && Math.abs(amps[k]) > fuse) : [];
      let note = "", bad = false;
      if (!known) note = this.t("noPhases");
      else if (over.length) { bad = this.isOn("fuse_overload"); note = this.t(bad ? "overload" : "brief", { p: this.names(over) }); }
      else if (n >= 0 && free[n] < 0) note = this.t("sunOver", { p: PHASES[n], a: this.fmt(-free[n]) });
      else if (basis === "production_hidden") note = this.t("hidden");
      else if (basis === "without_production") note = this.t("sunStops");
      const power = `<button data-e="${esc(selling ? this.e.power_export : this.e.power_import)}"><b class="big">${this.fmt((selling ? sold : bought) / 1000, 2)}<small>kW</small></b><span>${this.t(selling ? "selling" : "buying")}</span></button>`;
      const most = basis === "production_hidden" ? "roomMax" : "roomOn";
      const room = known && n >= 0 && free[n] >= 0 && !over.length ? `<button data-e="${esc(this.e.free_current)}"><b class="big">${this.fmt(free[n])}<small>A</small></b><span>${this.t(most, { p: PHASES[n] })}</span></button>` : "";
      const phases = known ? `<div class="phases">${amps.map((a, k) => this.strip(k, a === null ? null : Math.abs(a), 0, fuse, "button", `data-e="${esc(this.e[`current_l${k + 1}`])}"`, a !== null && watts[k] < 0)).join("")}</div><p class="dim">${this.t("fuse", { a: fuse })}</p>` : "";
      const rail = this.chosen().map((id) => {
        const s = this._hass.states[id], w = id.startsWith("sensor.") ? this.num(id) : null;
        const on = w !== null ? s.attributes.running ?? w > 10 : !!s && !["off", "unavailable", "unknown"].includes(s.state);
        const value = w !== null ? (on ? `${this.t(w >= 1 ? "running" : "pausing")}${w >= 1 ? `, ${this.kw(id, w)}` : ""}` : this.t("resting")) : s ? this._hass.formatEntityState?.(s) ?? s.state : this.t("unknown");
        return `<button class="${on ? "on" : ""}" data-e="${esc(id)}"><ha-state-icon data-i="${esc(id)}"></ha-state-icon><b>${esc(this.nameOf(id))}</b><span>${esc(value)}</span></button>`;
      }).join("");
      return `<div class="hero">${power}${room}</div>${phases}${note ? `<p class="${bad ? "bad" : over.length || (n >= 0 && free[n] < 0) ? "" : "dim"}">${note}</p>` : ""}${this.hour()}${rail ? `<div class="rail">${rail}</div>` : ""}`;
    }
  }

  class Fit extends Base {
    static key = "fit";
    static examples(t) { return [{ name: t.sauna, power: 6000, phases: "3" }, { name: t.car, power: 3680, phases: "L1" }, { name: t.water, power: 3000, phases: "3" }]; }
    static getStubConfig(hass) { return { ...super.getStubConfig(hass), loads: this.examples(TEXT[lang(hass)]) }; }
    static schema(t) {
      return [{ name: "taught", default: true, selector: { boolean: {} } }, { name: "loads", selector: { object: { multiple: true, label_field: "name", fields: {
        name: { label: t("name"), required: true, selector: { text: {} } },
        power: { label: t("power"), required: true, selector: { number: { min: 1, max: 50000, mode: "box", unit_of_measurement: "W" } } },
        phases: { label: t("phases"), selector: { select: { options: [{ value: "3", label: t("three") }, ...PHASES, ...["L1+L2", "L1+L3", "L2+L3"].map((v) => ({ value: v, label: v.replace("+", ` ${t("and")} `) }))] } } },
        entity: { label: t("entity"), selector: { entity: { filter: [{ domain: "switch" }, { domain: "sensor", device_class: "power" }] } } },
      } } } }];
    }
    extra() { return [...(this._config.loads || []).map((l) => l.entity).filter(Boolean), ...this.taught()]; }
    needs(id) {
      const w = this._hass.states[id]?.attributes.phase_watts;
      return Array.isArray(w) && w.some((v) => v > 0) ? w : null;
    }
    /** Appliances taught to this meter whose phases are known, the biggest first. */
    taught() {
      if (this._config.taught === false) return [];
      const device = meterOf(this._hass, this._config.device), sum = (id) => this.needs(id).reduce((a, w) => a + w);
      return ofKind(this._hass, "appliance_power").filter((id) => meterOf(this._hass, this._hass.entities[id].device_id) === device && this.needs(id)).sort((a, b) => sum(b) - sum(a));
    }
    /** Taught appliances with their measured power, then those of the settings. The examples step aside. */
    rows() {
      const taught = this.taught(), own = this._config.loads || [], used = new Set(own.map((l) => l.entity)), names = new Set(taught.map((id) => this.nameOf(id).toLowerCase()));
      const examples = Object.values(TEXT).flatMap((t) => this.constructor.examples(t));
      const alike = (l) => taught.some((id) => Math.abs(this.needs(id).reduce((a, w) => a + w) / l.power - 1) < 0.15);
      const example = (l) => examples.some((x) => x.name === l.name && ((x.power === Number(l.power) && x.phases === l.phases) || alike(l)));
      return [
        ...taught.filter((id) => !used.has(id)).map((id) => ({ name: this.nameOf(id), entity: id, key: id })),
        ...own.map((l, i) => ({ ...l, key: String(i) })).filter((l) => l.entity || !taught.length || !(example(l) || names.has(String(l.name).toLowerCase()))),
      ].map((l) => {
        const watts = this.needs(l.entity);
        if (watts) return { ...l, watts, power: watts.reduce((a, w) => a + w), used: [0, 1, 2].filter((n) => watts[n] > 0) };
        const wanted = PHASES.filter((p) => String(l.phases || "3").includes(p)), on = (wanted.length ? wanted : PHASES).map((p) => PHASES.indexOf(p));
        return { ...l, used: on, watts: PHASES.map((_, n) => (on.includes(n) ? Number(l.power) / on.length : 0)) };
      });
    }
    act(index) {
      this._sel ??= new Set();
      if (!this._sel.delete(index)) this._sel.add(index);
      this.paint();
      this.shadowRoot.querySelector(`[data-h="${index}"]`)?.focus({ preventScroll: true });
    }
    setConfig(config) { this._sel = null; super.setConfig(config); }
    /** Highest power of the last half an hour: a thermostat may be pausing right now. A kettle that ran once is not. */
    recent() {
      const ids = this.extra().filter((id) => id.startsWith("sensor.")), step = 300000;
      if (!ids.length) return {};
      const data = this.stats("recent", Math.floor(Date.now() / step) * step - 6 * step, null, "5minute", ids, ["max"]);
      if (data) this._recent = Object.fromEntries(Object.entries(data).map(([id, rows]) => [id, this.needs(id) && rows.filter((r) => r.max > 50).length < 3 ? 0 : Math.max(0, ...rows.map((r) => r.max || 0))]));
      return this._recent || {};
    }
    body() {
      const fuse = this.fuse();
      if (!this.e.free_current || !fuse) return `<p class="dim">${this.t("noPhases")}</p>`;
      const free = this.three("free_current"), recent = this.recent();
      const list = this.rows();
      if (!list.length) return `<p class="dim">${this.t("pickLoads")}</p>`;
      const loads = list.map((l) => {
        const need = l.watts.map((w) => w / VOLT), sensor = l.entity?.startsWith("sensor.");
        const watts = sensor ? this.num(l.entity) : null, on = sensor ? watts > 50 : this._hass.states[l.entity]?.state === "on";
        return { l, i: l.key, used: l.used, need, big: l.power > 0, watts, on, paused: sensor && !on && (recent[l.entity] > 50 || !!this._hass.states[l.entity]?.attributes.running), picked: !!this._sel?.has(l.key) };
      });
      const now = free.map((f) => (f === null ? null : fuse - f));
      // An appliance that is on may be pausing: keep room for its whole power
      const pool = now.map((a) => a ?? 0), held = [0, 0, 0];
      for (const x of loads.filter((x) => x.on || x.paused).sort((a, b) => (b.watts !== null) - (a.watts !== null)))
        for (const n of x.used) {
          const drawn = Math.min(pool[n], x.need[n], x.watts === null || !x.big ? Infinity : (x.watts / x.l.power) * x.need[n]);
          pool[n] -= drawn;
          held[n] += x.big ? x.need[n] - drawn : 0;
        }
      const base = now.map((a, n) => (a === null ? null : a + held[n])), add = [0, 0, 0];
      const picked = loads.filter((x) => x.picked && !x.on && !x.paused && x.big);
      for (const x of picked) for (const n of x.used) add[n] += x.need[n];
      const slim = Math.max(2, fuse * 0.1), unsure = this.basis() === "production_hidden";
      const judge = (more, used) => {
        if (used.some((n) => base[n] === null)) return null;
        const left = used.map((n) => fuse - base[n] - more[n]), k = left.indexOf(Math.min(...left));
        return { p: PHASES[used[k]], left: left[k], key: left[k] < 0 ? "fitsNot" : unsure ? "fitsMaybe" : left[k] < slim ? "fitsBarely" : "fitsAll" };
      };
      const all = judge(add, [0, 1, 2]);
      let head, sub;
      if (!all) { head = this.t("unknown"); sub = this.t("noData"); }
      else if (!picked.length && all.left >= 0) { head = `${this.fmt(all.left)}<small>A</small>`; sub = `${this.t(unsure ? "roomMax" : "roomOn", { p: all.p })}. ${this.t("pick")}`; }
      else { head = this.t(all.key); sub = this.t(all.left < 0 ? (picked.length ? "exceedsBy" : "fullNow") : "leaves", { p: all.p, a: this.fmt(Math.abs(all.left)) }); }
      let priced = false;
      const rows = loads.map((x) => {
        const busy = x.on || x.paused, more = [...add];
        if (!x.picked) for (const n of x.used) more[n] += x.need[n];
        const v = x.big ? judge(more, x.used) : null;
        const dear = !busy && v && v.left >= 0 ? this.price(x.l.power / 1000, picked.filter((y) => y !== x).reduce((sum, y) => sum + y.l.power / 1000, 0)) : null;
        if (dear) priced = true;
        const text = x.on ? this.t("on") : x.paused ? this.t("paused") : x.picked && !dear ? "" : `${this.t(v ? v.key : "unknown")}`;
        return `<button ${busy ? "disabled" : `data-h="${esc(x.i)}" aria-pressed="${x.picked}"`}><span class="tick"></span><span>${esc(x.l.name)}<span class="dim">${this.fmt(Number(x.l.power) / 1000 || 0)} kW, ${x.used.length === 3 ? this.t("three").toLowerCase() : this.names(x.used.map((n) => PHASES[n]))}</span></span>${dear ? `<span class="rise"><b>${this.t("gridFee", { a: this.monthly(dear.cost) })}</b>${dear.wait ? ` ${this.t("fromHour", { a: esc(dear.wait) })}` : ""}</span>` : ""}<span class="${!busy && !x.picked && v?.left < 0 ? "bad" : dear ? "cost" : ""}">${text}</span></button>`;
      }).join("");
      const basis = { production_hidden: "hidden", without_production: "sunStops" }[this.basis()];
      return `<div aria-live="polite"><b class="big ${all?.left < 0 ? "bad" : ""}">${head}</b><p style="margin:4px 0 18px">${sub}</p></div><div class="phases cmp">${base.map((a, n) => this.strip(n, a, add[n], fuse, "div")).join("")}</div><div class="loads">${rows}</div><p class="dim">${basis ? `${this.t(basis)} ` : ""}${this.t("groupFuse")}${priced ? ` ${this.t(this.power().sim ? "feeNoteSim" : "feeNote")}` : ""}</p>`;
    }
    /** What starting an appliance now adds to the power fee beside the other picked ones, and whether the next hour is free of it. */
    price(kw, others) {
      const fee = this.power(), f = this.num(this.e.hour_forecast), now = (this.num(this.e.power_import) ?? 0) / 1000 - (this.num(this.e.power_export) ?? 0) / 1000;
      if (!fee || f === null) return null;
      const left = 3600000 - (Date.now() % 3600000), before = f / 1000 + (others * left) / 3600000, after = before + (kw * left) / 3600000;
      const cost = this.costOf(after, fee) - this.costOf(before, fee);
      if (after <= fee.h.active_real_ceiling_kw || cost < 0.005) return null;
      const next = this.local(Date.now() + left), night = next.hour < 7 || next.hour >= 22, rolling = fee.b.aggregation_rule === "rolling_12_months_max";
      // A new month begins from nothing, and a peak of 12 months may leave at the same time
      const billed = next.month === this.local(Date.now()).month ? fee.h.active_billing_ceiling_kw : rolling ? Math.min(fee.h.active_billing_ceiling_kw, fee.b.next_highest_peak_kw ?? 0) : fee.h.threshold_kw;
      const most = Math.max(billed / (night ? fee.h.night_weight : 1), (this._hass.states[this.e.hour_forecast].attributes.limit || 0) / 1000);
      return { cost, wait: left <= 1800000 && now + others + kw <= most ? this.hourOnly(next.hour) : "" };
    }
  }

  class Flow extends Base {
    static key = "flow";
    static schema() { return [{ name: "entities", selector: { entity: { multiple: true, filter: { domain: "sensor", device_class: "power" } } } }, { name: "gauges", help: "gaugesHow", default: true, selector: { boolean: {} } }]; }
    extra() { return [...this.chosen(), ...ofKind(this._hass, "power_production"), ...ofKind(this._hass, "power_consumption")]; }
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
    body() { return this.unavailable() ? `<p>${this.t("noData")}</p>` : `${this.gauges()}<svg role="img" aria-label="${esc(this.t("flowD"))}" height="${this._h || 0}"></svg><p class="dim" hidden>${this.t("idle")}</p>`; }
    /** The load of each phase against the main fuse, because the fuse of one phase may be full although the total is small. */
    gauges() {
      const amps = this.three("current"), watts = this.three("power"), fuse = this.fuse();
      if (this._config.gauges === false || !fuse || amps.some((a) => a === null)) return "";
      return `<div class="dials">${PHASES.map((name, n) => {
        const kw = watts[n] === null ? "–" : `${this.fmt(watts[n] / 1000, 2)} kW`, a = Math.abs(amps[n]);
        return `<button data-e="${esc(this.e[`current_l${n + 1}`])}" aria-label="${esc(`${name}, ${kw}, ${this.fmt(a)} A / ${this.fmt(fuse, 0)} A`)}">${this.gauge(a, fuse, 64)}<span><b>${name}</b> ${kw}</span></button>`;
      }).join("")}</div>`;
    }
    after() {
      const svg = this.shadowRoot.querySelector('svg[role="img"]');
      if (!svg) return;
      const bought = this.num(this.e.power_import), sold = this.num(this.e.power_export) || 0;
      const src = [{ n: this.t("grid"), v: bought, c: "var(--buy)", id: this.e.power_import }];
      for (const id of ofKind(this._hass, "power_production")) src.push({ n: this.label(id), v: Math.max(0, this.num(id) || 0), c: "var(--sun)", id });
      const out = [];
      const loads = [...ofKind(this._hass, "power_consumption").map((id) => [id, this.label(id)]), ...this.chosen().map((id) => [id, this.nameOf(id)])];
      const blind = sold >= 5 && src.length === 1;
      if (blind) src.push({ n: this.t("own"), v: Math.max(0, sold + loads.reduce((a, [id]) => a + Math.max(0, this.num(id) || 0), 0) - bought), c: "var(--sun)", id: this.e.power_export });
      const total = src.reduce((a, s) => a + s.v, 0);
      let left = Math.max(0, total - sold);
      // Measured appliances go first. An estimated one that no longer fits has just stopped: the next reading tells it
      for (const [id, n, v] of loads.map(([id, n]) => [id, n, this.num(id) || 0]).sort((a, b) => this.guessed(a[0]) - this.guessed(b[0]) || b[2] - a[2])) {
        if (this.guessed(id) && v * 0.85 - 60 > left) continue;
        const part = Math.min(left, v); // meters are not read at the same moment
        if (part >= 5) out.push({ n, v: part, id, about: this.guessed(id), c: "var(--state-icon-color,#44739e)" });
        left -= part;
      }
      out.sort((a, b) => b.v - a.v);
      // Nothing is known about the appliances yet: the phases are all that the meter tells
      const watts = this.three("power"), blank = !loads.length && !blind && src.length === 1 && watts.every((w) => w !== null && w >= 0) && sold < 5;
      if (blank) watts.forEach((w, n) => { if (w >= 5) out.push({ n: this.t("phase", { p: PHASES[n] }), v: w, id: this.e[`power_l${n + 1}`], c: "var(--state-icon-color,#44739e)" }); });
      else if (left >= 5) out.push({ n: this.t(loads.length ? "unnamed" : "other"), v: left });
      if (sold >= 5) out.push({ n: this.t("sale"), v: Math.min(sold, total), id: this.e.power_export, c: "var(--sell)" });
      const shown = src.filter((s) => s.v >= 5), sum = out.reduce((a, o) => a + o.v, 0);
      svg.nextElementSibling.hidden = sum > 0 && !blind && !blank;
      svg.nextElementSibling.textContent = this.t(!(sum > 0) ? "idle" : blind ? "ownPart" : "nothingShort");
      svg.style.display = sum > 0 ? "" : "none";
      if (!sum) return;
      const W = Math.max(240, svg.clientWidth || (this._w || 400) - 32), gap = 38, side = Math.min(118, W * 0.28), wide = Math.min(170, W * 0.38);
      // It does not shrink again when an appliance stops, so that the page below stays where it is
      const H = Math.max(out.length * gap + 120, this._h || 0), k = (H - gap * out.length) / sum, x0 = side, x1 = W - wide;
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
        h += `<g data-e="${esc(s.id)}"><title>${esc(s.n)}: ${kw(s.v)}</title><rect x="${x0}" y="${sy}" width="8" height="${Math.max(2, size)}" rx="2" style="fill:${s.c}"/><text x="${x0 - 8}" y="${mid - 6}" text-anchor="end">${esc(cut(s.n, side - 8))}</text><text class="big" x="${x0 - 8}" y="${mid + 16}" text-anchor="end" style="font-size:${side < 100 ? 17 : 21}px">${this.fmt(s.v / 1000, 2)}<tspan dx="3">kW</tspan></text></g>`;
        sy += size + gap;
      }
      for (const o of out) {
        const mid = o.y + (o.v * k) / 2;
        h += `<g ${o.id ? `data-e="${esc(o.id)}"` : ""}><title>${esc(o.n)}: ${kw(o.v)}</title><rect x="${x1}" y="${o.y}" width="8" height="${Math.max(2, o.v * k)}" rx="2" style="fill:${o.c || "var(--state-inactive-color,#9e9e9e)"}"/><text x="${x1 + 16}" y="${mid - 3}">${esc(cut(o.n, wide - 16))}</text><text class="d" x="${x1 + 16}" y="${mid + 14}">${o.about ? this.t("about", { a: `${this.fmt(o.v / 1000)} kW` }) : kw(o.v)}</text></g>`;
      }
      svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
      this._h = H;
      svg.style.height = `${H}px`;
      svg.innerHTML = h;
    }
  }

  const IMPORT = `https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=${encodeURIComponent("https://github.com/PilcQ/ha-sahkotaulu/blob/main/blueprints/automation/sahkotaulu/nollavika.yaml")}`;

  class Volt extends Base {
    static key = "volt";
    static schema() { return [{ name: "phone", help: "phoneHow", selector: { text: { type: "tel" } } }]; }
    /** A trial never hides a real warning. */
    trial() { return !this.alarm() && this._try?.at === "on"; }
    bare() { return this.alarm() || this.trial(); }
    body() {
      if (!this.e.voltage_l1 && !this.e.voltage_l2 && !this.e.voltage_l3) return `<p class="dim">${this.t("noVolt")}</p>`;
      const volts = this.three("voltage"), known = volts.filter((v) => v !== null);
      if (this.alarm()) { this.endTrial(); return this.danger(volts); }
      if (this.trial()) return this.danger(volts, true);
      const at = (v) => Math.min(100, Math.max(0, ((v - 190) / 80) * 100)), wrong = (v) => v !== null && (v < 207 || v > 253);
      const rows = volts.map((v, n) => `<button class="v ${wrong(v) ? "bad" : ""}" data-e="${esc(this.e[`voltage_l${n + 1}`])}"><span>${PHASES[n]}</span><span><u></u><s></s>${v === null ? "" : `<i style="left:${at(v)}%"></i>`}</span><b>${v === null ? "–" : `${this.fmt(v)} V`}</b></button>`).join("");
      if (!known.length) return `${rows}<p>${this.t("noData")}</p>`;
      const out = PHASES.filter((_, n) => wrong(volts[n])), gap = Math.max(...known) - Math.min(...known);
      const notes = [];
      if (out.length) notes.push(this.t("out", { p: this.names(out) }));
      if (gap > 15) notes.push(this.t("skew", { a: this.fmt(gap, 0) }));
      return `${rows}<div class="scale">${[207, 253].map((v) => `<span style="left:${at(v)}%">${v}</span>`).join("")}</div><p class="${notes.length ? "bad" : "dim"}">${notes.join(" ") || (known.length === 3 ? this.t("ok") : "")}</p>${this.trying()}`;
    }
    /** The way to try the alarm. For administrators: it sounds on every phone of the home, and only they can read the blueprints. */
    trying() {
      if (!this.e.neutral_fault || !this._hass.user?.is_admin) return "";
      const at = this._try?.at, button = (what, text, main) => `<ha-button appearance="${main ? "accent" : "filled"}" class="${main ? "go" : ""}" data-h="${what}">${this.t(text)}</ha-button>`;
      if (!at) return `<button class="tryit" data-h="look"><ha-icon icon="mdi:bell-ring-outline"></ha-icon><span>${this.t("tryIt")}</span></button>`;
      if (at === "look") return `<div class="tries"><p class="dim">${this.t("tryLook")}</p></div>`;
      const say = (title, ...lines) => `<b>${this.t(title)}</b>${lines.map((l) => `<p>${this.t(l)}</p>`).join("")}`;
      const only = `${button("card", "tryCard")}${button("end", "back")}`;
      if (at === "ask") return `<div class="tries">${say("tryAsk", "tryHow", "tryTell")}${button("go", "tryGo", true)}${button("end", "back")}</div>`;
      if (at === "off") return `<div class="tries">${say("tryOff", "tryOffHow")}${button("open", "tryOpen", true)}${only}</div>`;
      return `<div class="tries">${at === "old" ? say("tryOld", "tryOldHow") : say("tryNone", "tryNoneHow")}${button("import", "tryImport", true)}${only}</div>`;
    }
    act(what) {
      if (what === "look") this.look();
      else if (what === "go") this.startTrial(true);
      else if (what === "card") this.startTrial(false);
      else if (what === "import") window.open(IMPORT, "_blank", "noopener");
      else if (what === "open") this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: this._try.ids[0] }, bubbles: true, composed: true }));
      else { this.endTrial(); this.paint(); }
    }
    /** Find the automations made from our blueprint for this sensor. */
    async look() {
      const mine = (this._try = { at: "look" });
      this.paint();
      let at = "none", ids = [];
      try {
        const ask = (item_type, item_id) => this._hass.callWS({ type: "search/related", item_type, item_id });
        const [near, prints] = await Promise.all([ask("entity", this.e.neutral_fault), this._hass.callWS({ type: "blueprint/list", domain: "automation" })]);
        const found = [];
        for (const id of near.automation || []) {
          const path = (await ask("automation", id)).automation_blueprint?.[0], meta = prints[path]?.metadata;
          if (path && /nollavika\.yaml$/.test(meta?.source_url || path)) found.push({ id, fresh: !!meta?.input?.phones });
        }
        const on = found.filter((f) => this._hass.states[f.id]?.state === "on"), fresh = on.filter((f) => f.fresh);
        // An old blueprint has only the user's own actions, and they would not say that this is a trial
        at = fresh.length ? "ask" : on.length ? "old" : found.length ? "off" : "none";
        ids = (at === "ask" ? fresh : found).map((f) => f.id);
      } catch { /* shown as not found */ }
      if (this._try !== mine) return;
      this._try = { at, ids };
      this.paint();
    }
    startTrial(send) {
      if (this.alarm()) return;
      const mine = (this._try = { at: "on", sent: send, ids: this._try?.ids });
      // Not awaited: the answer comes only when the notifications have ended
      if (send) this._hass.callService("automation", "trigger", { entity_id: mine.ids }).catch(() => { mine.failed = true; if (this._try === mine) this.paint(); });
      this._end = setTimeout(() => { if (this._try === mine) { this.endTrial(); this.paint(); } }, 60000);
      this.paint();
    }
    endTrial() { clearTimeout(this._end); this._try = null; }
  }

  const total = (rows) => {
    let kwh = 0, cost = 0, priced = 0, move = 0, moved = 0;
    for (const r of rows) {
      kwh += r.kwh;
      if (r.price !== null && r.price !== undefined) {
        cost += r.kwh * r.price; priced += r.kwh;
        if (r.move !== null && r.move !== undefined) { move += r.kwh * r.move; moved += r.kwh; }
      }
    }
    return { kwh, cost, priced, move, moved };
  };

  /** The page of the integration, where its settings are. */
  function openSettings() {
    history.pushState(null, "", `/config/integrations/integration/${DOMAIN}`);
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
  }

  class Clock extends Base {
    static key = "clock";
    static schema() { return [{ name: "hours", selector: { number: { min: 1, max: 12, mode: "box" } } }]; }
    watch() { return [this.e.price, this.e.transfer_price].filter(Boolean); }
    /** When the transfer price was last compared with the price list of the company, or typed by the user. */
    checked(move) {
      if (!move?.checked) return "";
      const day = esc(this.dateText(move.checked, true)), old = Date.now() - move.checked > 62 * 86400000;
      const link = /^https:/.test(move.list) ? `<a href="${esc(move.list)}" target="_blank" rel="noreferrer">${day}</a>` : day;
      return `<p class="dim checked">${this.t("sChecked", { a: link })}${old ? ` ${this.t("sOld")}` : ""}</p>`;
    }
    /** The last day of the contract and the days left. */
    endText(a) {
      const day = this.dateText(Date.parse(`${a.contract_end}T12:00:00Z`), true), left = a.contract_days_left;
      if (left === null || left === undefined) return day;
      return `${day} (${left < 0 ? this.t("ended") : left > 1 ? this.t("inDays", { n: left }) : this.t(left ? "tomorrow" : "today2")})`;
    }
    /** The settings that make the price, and for the admin the way to change them. */
    settings(move) {
      const a = this._hass.states[this.e.price]?.attributes || {}, two = (v) => this.perKwh(v, 2);
      const rows = [
        [this.t("oFrom"), TEXT.en[`o_${a.origin}`] ? (a.backup ? this.t("oBackup", { a: this.t(`o_${a.origin}`) }) : this.t(`o_${a.origin}`)) : ""],
        ...(a.company ? [[this.t("sSeller"), a.company]] : []),
        ...(a.next_price && !a.next_contract ? [[this.t("sNext", { a: this.dateText(a.next_price.from + 43200000) }), two(a.next_price.price)]] : []),
        ...(a.month_fee > 0 ? [[this.t("sFee"), this.t("perMonth", { a: this.money(a.month_fee) })]] : []),
        ...(a.contract_end ? [[this.t("sEnds"), this.endText(a)]] : []),
        ...(a.margin > 0 ? [[this.t("sMargin"), two(a.margin)]] : []),
        ...(move?.company ? [[this.t("sWho"), move.company]] : []),
        ...(move ? [[this.t(`k_${move.kind}`), two(move.now)], [this.t("sTax"), two(move.tax)], [this.t("sMonth"), this.t("perMonth", { a: this.money(move.month) })]] : [[this.t("sMove"), this.t("noTransfer")]]),
      ];
      return `<div class="check">${rows.map(([k, v]) => `<div><span class="dim">${esc(k)}</span><span>${esc(v)}</span></div>`).join("")}${this._hass.user?.is_admin ? `<ha-button appearance="filled" variant="brand" data-h="change">${this.t("change")}</ha-button>` : ""}</div>`;
    }
    /** A contract that the user has given before it begins. */
    coming() {
      const c = this._hass.states[this.e.price]?.attributes?.next_contract;
      if (!c || c.from <= Date.now()) return "";
      const p = this.local(c.from), n = this.local(Date.now()), days = Math.round((Date.UTC(p.year, p.month - 1, p.day) - Date.UTC(n.year, n.month - 1, n.day)) / 86400000);
      const title = this.t("newFrom", { n: c.company || this.t("newContract"), a: this.dateText(c.from, p.year !== n.year), b: this.t("atHour", { a: this.timeText(p.hour, p.minute) }) });
      const price = c.price !== null ? ` ${this.perKwh(c.price, 2)}` : c.margin > 0 ? ` + ${this.perKwh(c.margin, 2)}` : "";
      const when = days > 1 ? this.t("inDays", { n: days }) : this.t(days ? "tomorrow" : "today2");
      return `<div class="saving"><b>${esc(title)}</b><span class="dim">${esc(`${this.t(`o_${c.origin}`)}${price}, ${when}`)}</span></div>`;
    }
    act(hour) {
      if (hour === "change") {
        openSettings();
        return;
      }
      if (hour === "check") {
        this._check = !this._check;
        this.paint();
        this.shadowRoot.querySelector('[data-h="check"]')?.focus({ preventScroll: true });
        return;
      }
      this._pick = this._pick === hour ? null : hour;
      this.paint();
      this.shadowRoot.querySelector(`[data-h="${hour}"]`)?.focus({ preventScroll: true });
    }
    /** What waiting for the cheapest time saves. Only a car and a water heater run for hours, so others get a plain example. */
    saving(best) {
      if (best.now) return "";
      const each = best.instead - best.price;
      if (each * 10 < 0.05) return `<p class="dim">${this.t("savesLittle")}</p>`;
      const long = ofKind(this._hass, "appliance_power").map((id) => ({ id, a: this._hass.states[id]?.attributes || {} })).find(({ a }) => /car-electric|ev-station|water-boiler/.test(a.icon || ""));
      const kw = long ? (long.a.phase_watts || []).reduce((a, b) => a + b, 0) / 1000 : 0, kwh = kw >= 1 ? kw * best.n : 10;
      const title = kw >= 1 ? this.t("savesOne", { n: this.nameOf(long.id), a: this.money(each * kwh) }) : this.t("savesAny", { a: this.money(each * kwh) });
      return `<div class="saving"><b>${esc(title)}</b><span class="dim">${esc(this.t(kw >= 1 ? "savesHow" : "savesThen", { a: this.fmt(kwh, 0), h: best.n }))}</span></div>`;
    }
    /** The price of each hour from now on. The cheapest time stands out. */
    timeline(hours, best, pick) {
      if (hours.length < 2) return "";
      const top = Math.max(0.0001, ...hours.map((h) => h[1])), end = this.midnight(1), turn = hours.findIndex(([t]) => t >= end), at = (i) => `${((i / hours.length) * 100).toFixed(2)}%`;
      const bars = hours.map(([t, price], i) => {
        const name = esc(`${this.hourName(t)}: ${this.perKwh(price)}`), cheap = best && t >= best.start && t < best.start + best.n * 3600000;
        return `<button class="${cheap ? "cheap" : ""}" data-h="p:${t}" aria-pressed="${pick === `p:${t}`}" aria-label="${name}" title="${name}"><i style="height:${Math.max(2, (price / top) * 100).toFixed(1)}%"></i></button>`;
      }).join("");
      const marks = hours.map(([t], i) => [this.local(t).hour, i]).filter(([h, i]) => h % 6 === 0 && i > 0 && i < hours.length - 1);
      return `<div class="ahead"><div class="when"><span>${this.t("now")}</span>${turn > 2 ? `<span style="left:${at(turn)}">${this.t("tomorrow")}</span>` : ""}</div><div class="prices">${turn > 0 ? `<u style="left:${at(turn)}"></u>` : ""}${bars}</div><div class="daymarks" aria-hidden="true"><i></i>${marks.map(([h, i]) => `<span style="left:${at(i + 0.5)}">${this.hourOnly(h)}</span>`).join("")}</div></div>`;
    }
    hourName(t) { const h = this.local(t).hour, text = this.t("hour", { a: this.clockText(h) }); return t >= this.midnight(1) ? `${text}, ${this.t("tomorrow")}` : text; }
    /** What has been used in each hour of today. */
    usage(hours, pick) {
      const top = Math.max(0.1, ...hours.map((h) => h.kwh)), sum = hours.reduce((a, h) => a + h.kwh, 0);
      const bars = hours.map((h, i) => {
        const name = esc([this.t("hour", { a: this.clockText(i) }), ...this.hourLines(h)].join(", "));
        return h.seen ? `<button data-h="u:${i}" aria-pressed="${pick === `u:${i}`}" aria-label="${name}" title="${name}"><i style="height:${Math.max(2, (h.kwh / top) * 100).toFixed(1)}%"></i></button>` : "<span></span>";
      }).join("");
      return `<div class="used"><h4><span>${this.t("usedToday2")}</span><span class="dim">${this.t("used", { a: this.fmt(sum) })}</span></h4><div class="prices">${bars}</div><div class="daymarks" aria-hidden="true">${[0, 6, 12, 18].map((h) => `<span style="left:${((h + 0.5) / 24) * 100}%">${this.hourOnly(h)}</span>`).join("")}</div></div>`;
    }
    /** The cheapest time in words, or the hour that the user reads. */
    lead(hours, ahead, best) {
      const price = this.num(this.e.price), pick = this._pick || "";
      const shown = pick.startsWith("p:") ? ahead.find(([t]) => `p:${t}` === pick) : null, used = pick.startsWith("u:") ? hours[Number(pick.slice(2))] : null;
      let head;
      if (shown) head = [this.perKwh(shown[1]), this.hourName(shown[0])];
      else if (used?.seen) head = [this.t("used", { a: this.fmt(used.kwh) }), [this.t("hour", { a: this.clockText(Number(pick.slice(2))) }), ...this.hourLines(used).slice(1)].join(", ")];
      else if (best) {
        const what = this.t(best.n === 1 ? "cheapHour" : "cheapHours", { n: best.n }), day = this.t(best.start >= this.midnight(1) ? "tomorrow" : "today2");
        head = [best.now ? this.t("nowBest") : this.period(best), `${this.t(best.now ? "bestNow" : "bestThen", { w: what, d: day, a: this.perKwh(best.price) })}${best.now || price === null ? "" : ` ${this.t("insteadNow", { a: this.perKwh(price) })}`}`];
      } else if (price === null) head = [null, this.t("clockNoPrice")];
      else head = this.steady(ahead) ? [this.t("anyTime"), this.t("samePrice")] : [null, this.t(ahead.length ? "fewPrices" : "noAhead")];
      return `${head[0] ? `<b class="big">${esc(head[0])}</b>` : ""}<p>${esc(head[1]).replaceAll(" c/", "\u00A0c/")}</p>`;
    }
    /** The bars are narrow for a finger, so it may also slide along them. */
    after() {
      for (const plot of this.shadowRoot.querySelectorAll(".prices")) plot.addEventListener("pointermove", (ev) => {
        if (ev.pointerType !== "touch") return;
        const bar = [...plot.querySelectorAll("button")].find((b) => { const r = b.getBoundingClientRect(); return ev.clientX >= r.left && ev.clientX < r.right; });
        if (!bar || bar.dataset.h === this._pick) return;
        this._pick = bar.dataset.h;
        for (const b of this.shadowRoot.querySelectorAll(".prices button")) b.setAttribute("aria-pressed", b === bar);
        this.shadowRoot.querySelector(".lead").innerHTML = this._read();
      });
    }
    hourLines(h) { return [this.t("used", { a: this.fmt(h.kwh) }), ...(h.price !== null ? [this.perKwh(h.price)] : [])]; }
    body() {
      const data = this.day(0);
      if (!data) return this.waiting(data);
      const hours = Array.from({ length: 24 }, () => ({ kwh: 0, seen: false, prices: [] }));
      for (const r of data.main) {
        const h = hours[this.local(r.t).hour];
        h.kwh += r.kwh; h.seen = true;
        if (r.price !== null) h.prices.push(r.price);
      }
      for (const h of hours) h.price = h.prices.length ? h.prices.reduce((a, b) => a + b) / h.prices.length : null;
      const ahead = this.ahead(), best = this.cheapest(ahead), price = this.num(this.e.price), move = this.transfer(), pick = this._pick || "";
      this._read = () => this.lead(hours, ahead, best);
      const top = `<div class="lead" aria-live="polite">${this._read()}</div>`;
      const open = !!this._check, old = move?.checked && Date.now() - move.checked > 62 * 86400000;
      const row = price === null ? "" : `<button class="row top pricenow" data-h="check" aria-expanded="${open}"><span>${this.t("priceNow")}${move ? `<br><span class="dim">${this.t("priceParts")}</span>` : ""}</span><span><b>${esc(this.perKwh(price, 2))}</b><ha-icon icon="mdi:chevron-${open ? "up" : "down"}"></ha-icon></span></button>`;
      const split = !open ? "" : (move ? this.split("", { elec: price - move.now - move.tax, move: move.now, tax: move.tax }, (v) => this.perKwh(v, 2, "")) : "") + this.checked(move) + this.settings(move);
      return `${top}${this.timeline(ahead, best, pick)}${best ? this.saving(best) : ""}${this.usage(hours, pick)}${row}${this.coming()}${split}${old && !open ? this.checked(move) : ""}`;
    }
  }

  class Receipt extends Base {
    static key = "receipt";
    static schema() { return [{ name: "entities", selector: { entity: { multiple: true, filter: { domain: "sensor", device_class: "energy" } } } }, { name: "changes", help: "changesHow", selector: { boolean: {} } }, { name: "temperature", help: "billTempHow", selector: { entity: { filter: { domain: "sensor", device_class: "temperature" } } } }]; }
    static getStubConfig(hass) { const { temperature } = Weather.getStubConfig(hass); return { ...super.getStubConfig(hass), ...(temperature ? { temperature } : {}) }; }
    watch() { return [this.e.transfer_price, this.e.power_fee].filter(Boolean); }
    act(cmd) {
      if (cmd === "prices") return openSettings();
      if (cmd === "changes") { this._opened = !this.opened(); return this.paint(); }
      const [what, value] = cmd.split(":"), n = Number(value);
      if (what === "view") Object.assign(this, { _view: value, _offset: 0 });
      else if (what === "go") this._offset = Math.min(0, (this._offset || 0) + n);
      else Object.assign(this, { _view: what, _offset: n });
      this.paint();
    }
    /** The first day of the week, from 0 on Sunday. An automatic choice follows the country, because English is spoken also where a week starts on Monday. */
    weekStart() {
      const l = this._hass.locale || {}, n = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"].indexOf(l.first_weekday);
      if (n >= 0) return n;
      try {
        const country = this._hass.config.country, at = new Intl.Locale(country ? `${l.language.split("-")[0]}-${country}` : l.language);
        return ((at.getWeekInfo?.() ?? at.weekInfo).firstDay ?? 1) % 7;
      } catch { return 1; }
    }
    /** The steps of the time that the card shows, and where each step leads. */
    range(view, offset) {
      const n = this.local(Date.now()), today = Date.UTC(n.year, n.month - 1, n.day), from = (y, m, d) => Math.round((Date.UTC(y, m, d) - today) / 86400000);
      let days, to = (i) => `day:${days[i]}`;
      if (view === "year") {
        days = Array.from({ length: 13 }, (_, m) => from(n.year + offset, m, 1));
        to = (i) => `month:${offset * 12 + i - n.month + 1}`;
      } else {
        const start = view === "day" ? offset : view === "week" ? offset * 7 - ((new Date(today).getUTCDay() - this.weekStart() + 7) % 7) : from(n.year, n.month - 1 + offset, 1);
        const end = view === "day" ? start + 1 : view === "week" ? start + 7 : from(n.year, n.month + offset, 1);
        days = Array.from({ length: end - start + 1 }, (_, i) => start + i);
      }
      return { edges: days.map((d) => this.midnight(d)), to };
    }
    when(options, a, b) {
      const l = this._hass.locale || {}, f = new Intl.DateTimeFormat(l.language === "en" && l.date_format === "DMY" ? "en-GB" : l.language, { ...options, timeZone: this.zone() });
      return b ? f.formatRange(a, b) : f.format(a);
    }
    heading(view, offset, edges) {
      if (view === "day" && offset > -2) return this.t(offset ? "yesterday" : "today");
      const old = this.local(edges[0]).year !== this.local(Date.now()).year ? { year: "numeric" } : {}, day = { day: "numeric", month: "long", ...old };
      if (view === "day") return this.when({ weekday: "long", ...day }, edges[0]);
      if (view === "week") return this.when({ ...day, month: "short" }, edges[0], edges[edges.length - 1] - 43200000);
      return this.when(view === "year" ? { year: "numeric" } : { month: "long", year: "numeric" }, edges[0]);
    }
    /** The time to compare with: the one before, as far as the present one has come. A year is compared with the year before. */
    past(view, offset, edges) {
      const { edges: old } = this.range(view, offset - 1), last = old[old.length - 1], now = Date.now();
      if (offset < 0) return [old[0], last];
      const i = edges.findLastIndex((e) => e <= now), until = old[i] === undefined ? last : Math.min(old[i + 1] ?? last, old[i] + now - edges[i]);
      // Too little of a week, a month or a year has gone to compare anything
      // Whole hours, because a question that changes all the time would never get its answer
      return view !== "day" && now - edges[0] < 86400000 ? null : [old[0], Math.floor(until / 3600000) * 3600000];
    }
    /** How the use differs from the time before, and whether it was colder then. */
    versus(view, offset, edges, all, hasPrice, first, end, message) {
      const past = this.past(view, offset, edges), hour = 3600000;
      if (!past || !(first - edges[0] <= hour)) return "";
      let old;
      if (view === "day" && offset > -8) {
        const rows = this.day(offset - 1, [], "before")?.main, until = offset ? Infinity : past[0] + end - edges[0];
        old = rows?.length && rows[0].t - past[0] <= hour ? total(rows.filter((r) => r.t < until)) : null;
      } else {
        const found = this.ask("before", [past, message.main, message.price, message.transfer], { ...message, edges: past, others: [] }, hour);
        old = found?.steps[0] && found.first - past[0] <= hour ? found.steps[0] : null;
      }
      if (!old || !(old.kwh > 0)) return "";
      const whole = (x) => x.priced >= x.kwh * 0.99, money = hasPrice && whole(all) && whole(old), [a, b] = money ? [all.cost, old.cost] : [all.kwh, old.kwh], gap = Math.abs(a - b);
      const name = view === "month" ? this.t("inMonth", { m: this.when({ month: "long" }, past[0]) }) : view === "year" ? this.t("inYear", { m: this.when({ year: "numeric" }, past[0]) }) : this.t(`v_${view}${offset ? "_old" : ""}`);
      const amount = money ? this.money(gap, gap < 10 ? 2 : 0) : `${this.fmt(gap, gap < 10 ? 1 : 0)} kWh`, kind = gap < Math.abs(b) * 0.02 ? "Same" : a > b ? "More" : "Less";
      return `<p>${esc(this.t(`${money ? "cost" : "used"}${kind}`, { a: amount, b: offset ? name : this.t("sameTime", { b: name }) }))}${this.weather(view, offset, edges, past)}</p>`;
    }
    weather(view, offset, edges, past) {
      const id = this._config.temperature;
      if (!id || past[1] <= past[0]) return "";
      const step = view === "day" ? "hour" : "day", rows = (name, from, to) => (this.stats(name, from, to, step, [id], ["mean"])?.[id] || []).map((r) => r.mean).filter(Number.isFinite);
      const now = rows("warm", edges[0], offset ? edges[edges.length - 1] : null), then = rows("warmBefore", past[0], past[1]), n = Math.min(now.length, then.length), mean = (list) => list.reduce((a, b) => a + b, 0) / list.length;
      if (!n || Math.max(now.length, then.length) > n * 1.15 + 1) return "";
      const gap = Math.round(mean(now) - mean(then));
      return gap ? ` ${esc(this.t(gap < 0 ? "colder" : "warmer", { a: Math.abs(gap) }))}` : "";
    }
    /** What the whole month will cost if the rest of it goes as the month so far. */
    forecast(edges, cost, fees, first) {
      const now = Date.now(), from = Math.max(edges[0], first), gone = now - from;
      if (gone < 3 * 86400000) return "";
      const sum = cost + (cost / gone) * (edges[edges.length - 1] - now) + fees;
      return `<p class="dim">${esc(this.t("wholeMonth", { m: this.when({ month: "long" }, edges[0]), a: this.money(sum, 0) }))}</p>`;
    }
    opened() { return this._opened ?? !!this._config.changes; }
    /** What is not in the sum: the simulated power fee, and the other product of the same company. */
    besides(power, view) {
      const tell = (icon, text, kind = "") => `<div class="tell ${kind}"><ha-icon icon="mdi:${icon}"></ha-icon><span>${esc(text)}</span></div>`;
      const sim = power?.shadow, other = power?.comparison;
      const sum = sim?.reduce((a, m) => a + m.fee, 0), shown = !sim ? "" : tell("flask-outline", view === "year" ? this.t("simYear", { a: this.money(sum) }) : this.t("simMonth", { a: this.monthly(sum), b: this.fmt(sim[0].billable_kw), c: this.perKw(sim[0].price) }), "sim");
      if (!other) return shown;
      const name = this.t(`k_${other.kind}`), n = other.power ? this.t("withPower", { a: name }) : name, far = Math.abs(other.difference);
      return shown + tell("swap-horizontal", this.t(far < 0.1 ? "sameCost" : other.difference < 0 ? "cheaper" : "dearer", { n, a: this.money(far) }));
    }
    /** What changed: the values before and after, with the unit only once. */
    change({ side, parts }) {
      const pair = (text) => { const [a, b] = text(2)[0] === text(2)[1] ? text(3) : text(2); return `${a.replace(/[^\d]+$/, "")} → ${b}`; };
      const contract = ([kind, price]) => this.t(`k_${kind}`) + (price === null ? "" : ` ${this.perKwh(price, 2)}`);
      const value = (what, a, b) => {
        if (what === "company") return `${a} → ${b}`;
        if (what === "contract") return `${contract(a)} → ${contract(b)}`;
        if (what === "fuse") return `3 × ${this.fmt(a, 0)} A → 3 × ${this.fmt(b, 0)} A`;
        if (what === "power") return a === b ? this.t("newTerms") : pair((d) => [a, b].map((v) => this.t("perKw", { a: this.money(v, d) })));
        if (what === "month") return pair((d) => [a, b].map((v) => this.t("perMonth", { a: this.money(v, d) })));
        return pair((d) => [a, b].map((v) => this.perKwh(v, d)));
      };
      return {
        name: this.t(`c_${side}_${parts[0][0]}`),
        lines: parts.map(([what, a, b], i) => (["low", "margin"].includes(what) || (i && ["tax", "month", "power"].includes(what)) ? `${this.t(`p_${what}`)} ` : "") + value(what, a, b)),
      };
    }
    /** The changes of contracts in the time of the receipt, behind one row. */
    changes(list) {
      if (!list.length) return "";
      const open = this.opened(), date = ({ at }) => esc(this.when({ day: "numeric", month: "numeric" }, at + 43200000)), last = list[list.length - 1];
      const rows = () => list.map((c) => { const { name, lines } = this.change(c); return `<div class="was ${c.side}"><b>${date(c)}</b><span>${name}${lines.map((l) => `<span class="dim">${esc(l)}</span>`).join("")}</span></div>`; }).join("");
      const head = list.length > 1 ? [this.t("changesN", { n: list.length }), this.t("changesLast", { a: date(last) })] : [this.change(last).name, date(last)];
      return `<div class="changes"><button data-h="changes" aria-expanded="${open}"><ha-icon icon="mdi:swap-horizontal"></ha-icon><span><b>${head[0]}</b> <span class="dim">${head[1]}</span></span><ha-icon icon="mdi:chevron-${open ? "up" : "down"}"></ha-icon></button>${open ? `<div>${rows()}</div>` : ""}</div>`;
    }
    /** What each day of a week or a month cost, or each month of a year. A tap opens it. */
    bars(view, { edges, to }, steps, hasPrice, changes) {
      const list = steps.map((s) => (s ? (hasPrice ? s.cost : s.kwh) : null)), top = Math.max(...list.map((v) => v ?? 0));
      if (!(top > 0)) return "";
      const text = (v) => (hasPrice ? this.money(v, view === "year" ? 0 : 2) : `${this.fmt(v, view === "year" ? 0 : 1)} kWh`);
      const name = (i) => this.when(view === "year" ? { month: "long" } : view === "week" ? { weekday: "long" } : { day: "numeric", month: "long" }, edges[i]);
      const mark = (i) => (view === "year" ? this.when({ month: "narrow" }, edges[i]) : view === "week" ? this.when({ weekday: "short" }, edges[i]) : i % 7 ? "" : i + 1);
      const best = list.indexOf(top), found = list.map((_, i) => changes.filter(({ at }) => at + 43200000 >= edges[i] && at + 43200000 < edges[i + 1]));
      const sides = found.map((l) => ["elec", "move"].filter((side) => l.some((c) => c.side === side))), most = Math.max(...sides.map((l) => l.length));
      const tip = (v, i) => esc([`${name(i)}: ${text(v)}`, ...found[i].map((c) => this.change(c).name)].join(", "));
      return `<div class="steps" style="height:${88 + most * 11}px">${list.map((v, i) => `<button ${v === null ? "disabled" : `data-h="${to(i)}" title="${tip(v, i)}" aria-label="${tip(v, i)}"`}>${sides[i].map((side) => `<em class="${side}"></em>`).join("")}<i class="${i === best ? "top" : ""}" style="height:${((v ?? 0) / top) * 64}px"></i><small aria-hidden="true">${mark(i)}</small></button>`).join("")}</div>${list.filter(Boolean).length > 1 ? `<p class="dim best">${esc(this.t("highest", { a: name(best), b: text(top) }))}</p>` : ""}`;
    }
    body() {
      const view = this._view || "day", offset = this._offset || 0, ids = this.chosen("energy").filter((id) => id !== this.e.energy_import);
      const range = this.range(view, offset), { edges } = range, main = this.e.energy_import || this.e.power_import;
      const move = this.transfer(), seller = this._hass.states[this.e.price]?.attributes || {};
      const message = { type: "sahkotaulu/receipt", edges, main, ...(this.e.price ? { price: this.e.price } : {}), ...(this.e.transfer_price ? { transfer: this.e.transfer_price } : {}), others: ids };
      const found = this.ask("receipt", [edges, main, this.e.price, this.e.transfer_price, ids, seller.contract_changes, seller.company, seller.month_fee, move?.company, move?.kind, move?.month, move?.tax, this._hass.states[this.e.power_fee]?.state], message, offset === 0 && view !== "year" ? 300000 : 3600000);
      const arrow = (n, icon, key, on) => `<button data-h="go:${n}" aria-label="${this.t(key)}" ${on ? "" : "disabled"}><ha-icon icon="mdi:chevron-${icon}"></ha-icon></button>`;
      const tabs = `<div class="tabs four">${["day", "week", "month", "year"].map((k) => `<button data-h="view:${k}" aria-pressed="${k === view}">${this.t(k)}</button>`).join("")}</div><div class="turn">${arrow(-1, "left", "before", found?.earlier)}<b aria-live="polite">${esc(this.heading(view, offset, edges))}</b>${arrow(1, "right", "later", offset < 0)}</div>`;
      // Five-minute values are kept for ten days. After that a day is made of its hours
      const near = view === "day" && offset > -9, data = near ? this.day(offset, ids) : found;
      if (!data) return tabs + this.waiting(data);
      const sums = near ? data.main.length ? [total(data.main)] : [] : data.steps.filter(Boolean);
      const changes = found?.changes || [], changed = this.changes(changes);
      if (!sums.length) return `${tabs}${changed}<p class="dim">${this.t("noTime")}</p>`;
      const all = Object.fromEntries(["kwh", "cost", "priced", "move", "moved", "tax"].map((k) => [k, sums.reduce((a, s) => a + (s[k] || 0), 0)]));
      const items = ids.map((id) => ({ n: this.nameOf(id), about: this.guessed(id), ...(near ? total(data.others[id]) : data.items[id]) })).filter((i) => i.kwh >= 0.005).sort((a, b) => b.kwh - a.kwh);
      const sum = items.reduce((a, i) => a + i.kwh, 0), own = sum > all.kwh * 1.02 + 0.05, hasPrice = all.priced > 0;
      if (items.length && !own && all.kwh - sum >= 0.005) items.push({ n: this.t("rest"), kwh: all.kwh - sum, cost: Math.max(0, all.cost - items.reduce((a, i) => a + i.cost, 0)) });
      const energy = (v) => `${this.fmt(v, v < 1000 ? 1 : 0)} kWh`;
      const rows = items.map((i) => `<div class="row"><span>${esc(hyphenate(i.n))}</span><span class="dim">${i.about ? `<span role="img" aria-label="${esc(this.t("about", { a: "" }).trim())}">≈</span> ` : ""}${energy(i.kwh)}</span>${hasPrice && !own ? `<span>${this.money(i.cost)}</span>` : ""}</div>`).join("");
      const note = !hasPrice ? "noPrice" : all.priced < all.kwh * 0.99 ? "partPrice" : own ? "ownPower" : ids.some((id) => this.guessed(id)) ? "estimateShort" : ids.length ? "" : "nothingShort";
      // The contracts of the time of the receipt. Without them the present ones are the best guess
      const terms = {
        elec: found?.terms?.elec.length ? found.terms.elec : [{ from: null, company: seller.company, month: Number(seller.month_fee) || 0 }],
        move: found?.terms?.move.length ? found.terms.move : move ? [{ from: null, ...move }] : [],
      };
      const taxNow = terms.move.findLast((c) => (c.from ?? 0) <= edges[0]) || terms.move[0], tax = !move ? 0 : near || !found?.terms?.move.length ? all.moved * (taxNow?.tax || 0) : all.tax;
      const firms = (side) => terms[side].map((c) => c.company).filter((c, i, l) => c && c !== l.slice(0, i).findLast(Boolean)).join(" → ");
      // The fee of a contract is for a whole month, so a month with two contracts has a part of both
      const charge = (side, from, to, length = to - from) => terms[side].reduce((sum, c, i, l) => sum + ((c.month || 0) * Math.max(0, Math.min(to, l[i + 1]?.from ?? to) - Math.max(from, c.from ?? from))) / length, 0);
      // The fees of a month are the same whatever is used. A month and a year have them in the sum, a day and a week do not
      const day = this.local(edges[0]), days = new Date(Date.UTC(day.year, day.month, 0)).getUTCDate(), end = edges[edges.length - 1];
      const spans = view === "year" ? edges.slice(0, offset ? 12 : this.local(Date.now()).month).map((from, i) => [from, edges[i + 1]]).slice(data.steps.findIndex(Boolean)) : [[edges[0], end]];
      const fees = [["sElec", "elec", "var(--price)"], ["sMove", "move", "var(--move)"]].map(([k, side, c]) => [k, spans.reduce((a, [from, to]) => a + charge(side, from, to), 0), c]).filter(([, v]) => v > 0), monthly = fees.reduce((a, [, v]) => a + v, 0);
      const each = spans.map(([from, to]) => charge("elec", from, to) + charge("move", from, to)), even = each.every((v) => Math.abs(v - each[0]) < 0.005), fee = hasPrice && (view === "month" || view === "year") ? monthly : 0;
      // The power fee belongs to whole months, as the monthly fees
      const peaks = (hasPrice && found?.power?.months) || [], power = peaks.reduce((sum, m) => sum + m.fee, 0);
      const split = move && all.moved > 0 ? this.split(esc(this.t("fromWhat")), { elec: all.cost - all.move - tax, move: all.move, tax, fee, power }, (v) => this.money(v), { sElec: firms("elec"), sMove: firms("move") }) + (all.moved < all.priced * 0.99 ? `<p class="dim">${this.t("moveShort")}</p>` : "") : "";
      const daily = monthly / days, week = charge("elec", edges[0], end, days * 86400000) + charge("move", edges[0], end, days * 86400000);
      const aside = !monthly || !hasPrice && view !== "day" ? "" : view === "week" ? `<p class="dim">${this.t("weekFee", { b: this.money(week) })}</p>` : view === "day" ? `<div class="split"><h4>${this.t("monthFees")}</h4>${fees.map(([k, v, c]) => `<div class="kind" style="--c:${c}"><span>${this.t(k)}</span><span>${esc(this.t("perMonth", { a: this.money(v) }))}</span></div>`).join("")}<p class="dim">${this.t("monthFee", { b: this.money(daily) })}</p></div>` : "";
      const whole = this.t(offset || view === "day" ? "total" : "soFar"), how = view === "year" ? (even ? `${spans.length} × ${this.money(each[0])}` : "") : fees.length > 1 ? fees.map(([, v]) => this.money(v)).join(" + ") : "";
      const line = (name, last) => `<div class="row sum"><span>${name}</span><span>${energy(all.kwh)}</span>${hasPrice ? `<span>${this.money(last)}</span>` : ""}</div>`;
      const powerHow = view === "year" ? this.t("months", { a: new Set(peaks.map((m) => m.at)).size }) : peaks.length === 1 && peaks[0].billable_kw > 0 ? this.t("feeAll", { a: this.fmt(peaks[0].billable_kw), b: this.perKw(peaks[0].price) }) : "";
      const sumUp = fee || peaks.length ? `${line(this.t("usage"), all.cost)}${fee ? `<div class="row"><span>${this.t("monthFees")}</span><span class="dim">${how}</span><span>${this.money(fee)}</span></div>` : ""}${peaks.length ? `<div class="row"><span>${this.t("powerFee")}</span><span class="dim">${esc(powerHow)}</span><span>${this.money(power)}</span></div>` : ""}` : line(whole, all.cost);
      const first = near ? data.main[0].t : data.first, last = near ? data.main[data.main.length - 1].t + 300000 : null;
      const hero = `<div class="lead"><b class="big">${hasPrice ? esc(this.money(all.cost + fee + power)) : energy(all.kwh)}</b>${this.versus(view, offset, edges, all, hasPrice, first, last, message)}${view === "month" && !offset && hasPrice && all.priced >= all.kwh * 0.99 ? this.forecast(edges, all.cost, fee + power, first) : ""}</div>`;
      const since = found && !found.earlier && found.first - edges[0] > 3600000 ? `<p class="dim">${this.t("since", { a: esc(this.when({ day: "numeric", month: "long" }, found.first)) })}</p>` : "";
      return `${tabs}${hero}${view === "day" ? "" : this.bars(view, range, data.steps, hasPrice, changes)}${changed}<div class="bill ${hasPrice ? "" : "free"}">${rows}${sumUp}</div>${hasPrice ? this.besides(found?.power, view) : ""}${split}${aside}${since}${note ? `<p class="dim">${this.t(note)}</p>` : ""}${this._hass.user?.is_admin ? `<button class="goto" data-h="prices"><ha-icon icon="mdi:cog-outline"></ha-icon><span><b>${this.t("toPrices")}</b><span class="dim">${this.t("toPage")}</span></span><ha-icon icon="mdi:chevron-right"></ha-icon></button>` : ""}`;
    }
  }

  /** A card that knows the taught appliances and their runs. */
  class Learned extends Base {
    /** Readings come all the time. Painting for them would disturb typing and tapping. */
    watch() { return []; }
    set hass(hass) { super.hass = hass; this.listen(); }
    get hass() { return this._hass; }
    connectedCallback() { this.listen(); }
    disconnectedCallback() { this.leave(); }
    leave() {
      this._subscribed = null;
      clearInterval(this._clock);
      this._unsub?.then((stop) => stop()).catch(() => {});
      this._unsub = null;
    }
    listen() {
      const device = this._hass && meterOf(this._hass, this._config?.device);
      if (!this.isConnected || !device || this._subscribed === device) return;
      this.leave();
      this._subscribed = device;
      this._unsub = this._hass.connection.subscribeMessage((data) => { this._data = data; if (this.fresh()) this.paint(); }, { type: "sahkotaulu/appliances/subscribe", device_id: device });
      this._unsub.catch(() => { this._subscribed = null; });
      this.started();
    }
    started() {}
    /** Whether new data changes what the card shows. */
    fresh() { return true; }
    span(seconds) { const m = Math.max(1, Math.round(seconds / 60)); return m < 60 ? `${m} ${this.t("min")}` : `${this.fmt(m / 60, m % 60 ? 1 : 0)} ${this.t("h")}`; }
    /** Runs of a day as [start, end] in milliseconds. */
    spans(x, from, to) {
      const all = x.runs.map(([start, length]) => [start * 1000, (start + length) * 1000]);
      if (x.since) all.push([x.since * 1000, Date.now()]);
      return all.map(([a, b]) => [Math.max(a, from), Math.min(b, to)]).filter(([a, b]) => b > a);
    }
    /** Energy with its unit, on one line. */
    kwh(v) { return `${this.fmt(v, v < 10 ? 2 : 1)}\u00A0kWh`; }
    /** The clock times of runs, for example 7.05–7.40, 9.10–9.30. */
    times(spans) {
      const at = (ms) => { const p = this.local(ms); return this.timeText(p.hour, p.minute); };
      return spans.map(([a, b]) => `${at(a)}–${at(b)}`).join(", ");
    }
  }

  /** One look at the whole: is all well, what goes on now, what today costs, what still fits and when it is cheapest. */
  class Now extends Learned {
    static key = "now_";
    static schema() { return [{ name: "hours", selector: { number: { min: 1, max: 12, mode: "box" } } }, { name: "path", help: "pathHow", selector: { navigation: {} } }]; }
    watch() { return [...Object.values(this.e), ...ofKind(this._hass, "appliance_power")]; }
    fresh() { const found = this.found()?.id ?? null, same = found === this._found; this._found = found; return !same; }
    bare() { return this.alarm(); }
    /** An appliance that waits for a name. */
    found() { return this._hass.user?.is_admin ? this._data?.questions?.[0] : null; }
    /** A page of the ready view is given by its last part. */
    page(what) { const to = this._config.pages?.[what] || this._config.path; return !to ? "" : to.startsWith("/") ? to : `/${location.pathname.split("/")[1]}/${to}`; }
    act(what) {
      const [, page, id] = what.split("|"), to = this.page(page);
      if (to) { history.pushState(null, "", to); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } })); }
      else if (id) this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: id }, bubbles: true, composed: true }));
    }
    running() { return ofKind(this._hass, "appliance_power").map((id) => ({ id, w: this.num(id) || 0, by: this._hass.states[id].attributes.phase_watts || [] })).filter((a) => a.w >= 10).sort((a, b) => b.w - a.w); }
    /** The most serious thing first. Only what the meter tells is said to be well. */
    status() {
      const fuse = this.fuse(), amps = this.three("current"), volts = this.three("voltage"), fee = this.power(), f = this.num(this.e.hour_forecast), say = (kind, icon, title, text) => ({ kind, icon, title, text });
      const load = amps.map((a) => (a === null ? -1 : Math.abs(a))), n = load.indexOf(Math.max(...load)), known = fuse && !amps.includes(null);
      if (fuse && load[n] > fuse) {
        const who = this.running().filter((a) => a.by[n] > 0).slice(0, 2).map((a) => this.nameOf(a.id));
        return say(this.isOn("fuse_overload") ? "alert" : "warn", "alert-outline", this.t("full", { p: PHASES[n] }), `${this.t("fullHow", { a: this.fmt(load[n]), b: this.fmt(fuse, 0) })}${who.length ? ` ${this.t("onPhase", { n: this.names(who) })}` : ""}`);
      }
      const wrong = PHASES.filter((_, i) => volts[i] !== null && (volts[i] < 207 || volts[i] > 253));
      if (wrong.length) return say("alert", "alert-outline", this.t("voltOut"), this.t("out", { p: this.names(wrong) }));
      const most = fee ? fee.h.active_real_ceiling_kw : 0;
      // The start of an hour is a guess
      if (fee && f / 1000 > most && Date.now() % 3600000 > 600000) return say("warn", "alert-outline", this.t("hourOver"), this.t("hourOverHow", { a: this.fmt(f / 1000), b: this.fmt(most) }));
      if (fuse && load[n] >= NEAR * fuse) return say("warn", "alert-outline", this.t("tight", { p: PHASES[n] }), this.t("tightHow", { a: this.fmt(load[n]), b: this.fmt(fuse, 0) }));
      const well = [...(known ? ["checkFuse"] : []), ...(volts.includes(null) ? [] : ["checkVolt"]), ...(fee ? ["checkHour"] : [])].map((k) => this.t(k)), text = well.length ? this.names(well) : "";
      return say("", "check", this.t(text ? "fine" : "noChecks"), text && text[0].toUpperCase() + text.slice(1));
    }
    tiles() {
      const bought = this.num(this.e.power_import), sold = this.num(this.e.power_export), selling = sold > 0, top = this.running()[0], price = this.num(this.e.price);
      const list = [["now", selling ? this.e.power_export : this.e.power_import, "flash", selling ? "var(--sell)" : "var(--buy)", selling ? "tSell" : "tNow", `${this.fmt((selling ? sold : bought) / 1000, 2)} kW`, top ? `${this.nameOf(top.id)} ${this.kw(top.id, top.w, 1)}` : ""]];
      const data = this.day(0);
      if (data?.main.length) {
        const sum = total(data.main), kwh = this.t("used", { a: this.fmt(sum.kwh) });
        list.push(["today", this.e.energy_import || this.e.power_import, "receipt-text-outline", "var(--price)", "tToday", sum.priced > 0 ? this.money(sum.cost) : kwh, sum.priced > 0 ? kwh : ""]);
      } else list.push(["today", this.e.energy_import || this.e.power_import, "receipt-text-outline", "var(--price)", "tToday", "–", data === undefined ? this.t("loading") : ""]);
      const free = this.three("free_current");
      if (this.fuse() && !free.includes(null)) {
        const least = Math.min(...free), p = PHASES[free.indexOf(least)];
        list.push(["room", this.e.free_current, "plus", least > 0 ? "var(--success-color,#43a047)" : "var(--bad)", "tRoom", least > 0 ? `${this.fmt((least * VOLT) / 1000)} kW` : this.t("noRoom"), this.t("roomHow", { p, a: this.fmt(least) })]);
      }
      const best = this.cheapest();
      if (best) list.push(["cheap", this.e.price, "clock-outline", "var(--price)", "tCheap", best.now ? this.t("nowBest") : this.period(best), `${best.now ? "" : `${this.t(best.start >= this.midnight(1) ? "tomorrow" : "today2")}, `}${this.perKwh(best.price)}`]);
      else if (price !== null) list.push(["cheap", this.e.price, "clock-outline", "var(--price)", "tPrice", this.perKwh(price), this.steady() ? this.t("sameAll") : ""]);
      else if (this.num(this.e.hour_forecast) !== null) list.push(["hour", this.e.hour_forecast, "chart-bar", "var(--buy)", "tHour", `${this.fmt(this.num(this.e.hour_forecast) / 1000)} kW`, this.t("estimateHour")]);
      return `<div class="quad">${list.map(([page, id, icon, c, name, value, text]) => `<button data-h="go|${page}|${esc(id || "")}"><span class="k"><ha-icon icon="mdi:${icon}" style="--c:${c}"></ha-icon>${this.t(name)}</span><b>${esc(value)}</b><small>${esc(text)}</small></button>`).join("")}</div>`;
    }
    body() {
      if (this.alarm()) return this.danger(this.three("voltage"));
      const show = ({ kind, icon, title, text }) => `<div class="status ${kind}" ${kind ? 'role="status"' : ""}><ha-icon icon="mdi:${icon}"></ha-icon><span><b>${esc(title)}</b>${text ? `<span class="dim">${esc(text)}</span>` : ""}</span></div>`;
      if (this.unavailable()) return show({ kind: "warn", icon: "lan-disconnect", title: this.t("noReading"), text: this.t("noData") });
      const q = this.found();
      return `${show(this.status())}${this.tiles()}${q ? `<button class="newone" data-h="go|ask|"><span>${esc(this.t("newOne", { a: `${this.fmt(q.watts.reduce((a, b) => a + b, 0) / 1000)} kW` }))}<br><span class="dim">${this.t("newAsk")}</span></span>${this.page("ask") ? '<ha-icon icon="mdi:chevron-right"></ha-icon>' : ""}</button>` : ""}`;
    }
  }

  class BaseLoad extends Learned {
    static key = "base";
    static schema() { return [{ name: "nights", help: "nightsHow", default: 7, selector: { number: { min: 2, max: 14, step: 1, mode: "box" } } }]; }
    fresh() {
      const ran = this.ran(), same = ran === this._ran;
      this._ran = ran;
      return !same;
    }
    /** The latest nights measured in full, from midnight to six: the hours, the lowest power and the energy. */
    nights(data) {
      const count = Math.min(14, Math.max(2, Math.round(Number(this._config.nights)) || 7)), list = [];
      for (let day = -14; day <= 0; day++) {
        // Counted back from the next midnight, as a clock change makes the night an hour longer or shorter
        const from = this.midnight(day), to = this.midnight(day + 1) - 64800000;
        const rows = (id, key) => (data[id] || []).filter((r) => r.start >= from && r.start < to && Number.isFinite(r[key]));
        const hours = rows(this.e.power_import, "mean"), energy = rows(this.e.energy_import, "change");
        if (hours.length < Math.round((to - from) / 3600000)) continue;
        const sum = energy.length < hours.length ? hours.reduce((all, r) => all + r.mean / 1000, 0) : energy.reduce((all, r) => all + Math.max(0, r.change), 0);
        const [low, ...rest] = [...hours].sort((a, b) => a.mean - b.mean);
        list.push({ day, from, low, high: rest.at(-1) || low, w: low.mean, kwh: Math.max(0, sum) });
      }
      return list.slice(-count);
    }
    /** The energy of each night as a bar, the nights with the most and the least, and the ends of last night. */
    bars(list) {
      const mark = (up) => `<svg class="arrow" viewBox="0 0 10 8" aria-hidden="true"><path d="${up ? "M5 0l5 8H0z" : "M5 8L0 0h10z"}"/></svg>`;
      const kwh = (v) => `${this.fmt(v, v < 100 ? 1 : 0)}\u00A0kWh`, name = (n, weekday) => new Intl.DateTimeFormat(this._hass.locale?.language, { weekday, timeZone: this.zone() }).format(n.from);
      const row = (up, text, value) => `${mark(up)}<span>${text}</span><strong>${value}</strong>`;
      let html = "";
      if (list.length > 1) {
        const most = list.reduce((a, b) => (b.kwh > a.kwh ? b : a)), least = list.reduce((a, b) => (b.kwh < a.kwh ? b : a)), differ = kwh(most.kwh) !== kwh(least.kwh);
        // Long names of days and many bars do not fit side by side on a narrow card
        const short = list.length < 10 && list.every((n) => name(n, "short").length < 3);
        const bar = (n) => {
          const height = (n.kwh / Math.max(0.001, most.kwh)) * 96, text = kwh(n.kwh), low = height < text.length * 6.2 + 6, label = `<b>${text}</b>`;
          return `<div title="${esc(this.dateText(n.from))}: ${text}">${differ && (n === most || n === least) ? mark(n === most) : ""}${low ? label : ""}<u${low ? ' class="low"' : ""} style="height:${height}px">${low ? "" : label}</u><span>${esc(name(n, short ? "short" : "narrow"))}</span></div>`;
        };
        const day = (n) => ({ a: `${esc(name(n, "short"))} ${esc(this.dateText(n.from))}` });
        html = `<div class="nights${list.length < 10 ? "" : " many"}">${list.map(bar).join("")}</div>${differ ? `<div class="ends">${row(true, this.t("nightMost", day(most)), kwh(most.kwh))}${row(false, this.t("nightLeast", day(least)), kwh(least.kwh))}</div>` : ""}`;
      }
      const last = list.at(-1), hour = (r) => { const p = this.local(r.start), text = (h) => (p.minute ? this.timeText(h, p.minute) : this.hourOnly(h)); return { a: text(p.hour), b: text(p.hour + 1) }; };
      if (last.day !== (this.local(Date.now()).hour < 6 ? -1 : 0)) return html;
      return `${html}<div class="ends"><h4>${this.t("nightLast")}</h4>${row(true, this.t("nightHigh", hour(last.high)), `${this.fmt(last.high.mean, 0)}\u00A0W`)}${row(false, this.t("nightLow", hour(last.low)), `${this.fmt(last.w, 0)}\u00A0W`)}</div>`;
    }
    /** The taught appliances that ran last night, and the energy of each and of the whole home. */
    ran() {
      if (!this._data?.appliances.length) return "";
      const from = this.midnight(this.local(Date.now()).hour < 6 ? -1 : 0), to = from + 21600000;
      const list = this._data.appliances.map((a) => ({ a, spans: this.spans(a, from, to) })).filter((x) => x.spans.length).sort((x, y) => x.spans[0][0] - y.spans[0][0]);
      const main = this.e.energy_import || this.e.power_import, groups = list.filter(({ a }) => a.parts.length && a.energy).map(({ a }) => a.energy);
      const data = this.stats("night", from, to, "5minute", [main, ...groups].filter(Boolean), ["change", "mean"]);
      const sum = (id) => (data?.[id]?.length ? data[id].reduce((all, r) => all + (id === this.e.power_import ? r.mean / 12000 : Math.max(0, r.change || 0)), 0) : null);
      const whole = sum(main), all = whole === null ? "" : `<p>${this.t("nightAll", { a: this.kwh(whole) })}</p>`;
      if (!list.length) return `<div class="rest">${all}<p class="dim">${this.t("nightNone")}</p></div>`;
      // The parts of a group have no usual power, so its energy comes from its own sensor
      const used = ({ a, spans }) => (a.parts.length ? sum(a.energy) : (a.total * spans.reduce((ms, [x, y]) => ms + y - x, 0)) / 3.6e9);
      const energy = (x) => { const v = used(x); return v === null ? "" : `<br>${this.kwh(v)}`; };
      const icon = ({ a, spans }) => `<button data-e="${esc(a.power || "")}" title="${esc(this.times(spans))}"><ha-state-icon data-i="${esc(a.power || "")}" data-icon="${esc(a.icon || "")}"></ha-state-icon><span>${esc(hyphenate(a.name))}<br><span class="dim">${this.span(spans.reduce((sum, [x, y]) => sum + y - x, 0) / 1000)}${energy({ a, spans })}</span></span></button>`;
      return `<div class="rest"><h4>${this.t("nightRan")}</h4><div class="idle">${list.map(icon).join("")}</div>${all}<p class="dim">${this.t("nightHow", { a: this.clockText(0), b: this.clockText(6) })}</p></div>`;
    }
    body() {
      const data = this.stats("base", this.midnight(-14), null, "hour", [this.e.power_import, this.e.energy_import, this.e.price, this.e.transfer_price].filter(Boolean), ["change", "mean"]);
      if (!data) return this.waiting(data);
      const list = this.nights(data);
      if (!list.length) return `<p class="dim">${this.t("baseWait")}</p>${this.ran()}`;
      const sorted = list.map((n) => n.w).sort((a, b) => a - b), m = sorted.length >> 1, w = sorted.length % 2 ? sorted[m] : (sorted[m - 1] + sorted[m]) / 2;
      const price = this.average(data);
      const year = w * 8.76;
      const text = price === null ? this.t("baseYear", { a: this.fmt(year, 0) }) : this.t("baseCost", { a: this.fmt(year, 0), b: this.money(year * price, 0), c: this.money(876 * price, 0) });
      return `<button class="big" data-e="${esc(this.e.power_import)}">${this.fmt(w, 0)}<small>W</small></button><p style="margin-top:4px">${text}</p>${this.bars(list)}<p class="dim">${this.t(list.length > 1 ? "baseNote" : "baseOne", { a: list.length, b: this.clockText(0), c: this.clockText(6) })}</p>${this.ran()}`;
    }
  }

  class Peak extends Learned {
    static key = "peak";
    watch() { return [this.e.hour_forecast, this.e.month_peak, this.e.power_fee].filter(Boolean); }
    /** What the power fee of this month is made of. Each way of billing has its own picture. */
    fee({ h, b, sim }) {
      const n = (v) => this.fmt(v), rule = b.aggregation_rule, tops = b.top_hours || [], sum = sim ? b.shadow_monthly_fee_eur : this.num(this.e.power_fee), month = (ms, o) => new Intl.DateTimeFormat(this._hass.locale?.language, { ...o, timeZone: this.zone() }).format(ms);
      const first = (key) => Date.parse(`${key}-15T12:00:00Z`), hour = (ms) => `${new Intl.DateTimeFormat(this._hass.locale?.language, { weekday: "short", timeZone: this.zone() }).format(ms)} ${this.dateText(ms)} ${this.t("atHour", { a: this.hourOnly(this.local(ms).hour) })}`;
      const how = !tops.length ? this.t("feeNone") : rule === "top_3_monthly" && tops.length < 3 ? this.t("feeFew") : !(b.billable_kw > 0) ? this.t("feeUnder", { a: n(b.billing_peak_kw), b: n(h.threshold_kw) }) : h.threshold_kw > 0 ? this.t("feeOver", { a: n(b.billing_peak_kw), b: n(h.threshold_kw), c: n(b.billable_kw), d: this.perKw(b.unit_price_eur_kw) }) : this.t("feeAll", { a: n(b.billing_peak_kw), b: this.perKw(b.unit_price_eur_kw) });
      let picture = "", note;
      if (rule === "top_3_monthly") {
        picture = tops.length ? `<div class="boxes">${[0, 1, 2].map((i) => { const t = tops[i]; return `<div><small>${this.t(`top_${i + 1}`)}</small><b>${t ? `${n(t.weighted_kw)} kW` : "–"}</b>${t ? `<small>${t.night_weighted ? "<ha-icon icon=\"mdi:weather-night\"></ha-icon> " : ""}${esc(hour(Date.parse(t.hour_start)))}${t.night_weighted ? `<br>${this.t("metered", { a: n(t.raw_kw) })}` : ""}</small>` : ""}</div>`; }).join("")}</div>${tops.length > 2 ? `<p>${this.t("nextRaises", { a: n(Math.max(h.threshold_kw, b.billing_peak_kw)) })}</p>` : ""}` : "";
        note = this.t("rule3");
      } else if (rule === "rolling_12_months_max") {
        const list = b.month_peaks || [], top = Math.max(1, ...list.map(([, kw]) => kw));
        picture = list.length ? `<div class="twelve">${list.map(([key, kw]) => { const text = `${month(first(key), { month: "long", year: "numeric" })}: ${n(kw)} kW`; return `<span class="${key === b.rolling_peak_month ? "top" : ""}" title="${esc(text)}" role="img" aria-label="${esc(text)}"><i style="height:${Math.max(2, (kw / top) * 64).toFixed(1)}px"></i>${esc(month(first(key), { month: "narrow" }))}</span>`; }).join("")}</div>` : "";
        if (b.peak_expires_date) picture += `<p>${esc(this.t("leaves12", { a: month(first(b.rolling_peak_month), { month: "numeric", year: "numeric" }), b: b.expires_in_days, c: this.dateText(Date.parse(`${b.peak_expires_date}T12:00:00Z`)), d: n(b.next_highest_peak_kw), e: this.monthly(Math.max(0, b.next_highest_peak_kw - h.threshold_kw) * b.unit_price_eur_kw) }))}</p>`;
        note = this.t("rule12");
      } else {
        const top = Math.max(h.threshold_kw, ...tops.map((t) => t.weighted_kw)) * 1.05 || 1, part = (kw) => `<i style="width:${((Math.max(0, kw) / top) * 100).toFixed(1)}%"></i>`, edge = h.threshold_kw || Infinity;
        picture = tops.length ? `<div class="five">${tops.map((t) => `<span class="dim">${esc(hour(Date.parse(t.hour_start)))}</span><div>${part(Math.min(t.weighted_kw, edge))}${t.weighted_kw > edge ? part(t.weighted_kw - edge) : ""}</div><span>${n(t.weighted_kw)} kW</span>`).join("")}</div>` : "";
        note = this.t(tops.some((t) => t.weighted_kw > edge) ? "rule1Over" : "rule1");
      }
      const more = [note, h.night_weight < 1 ? this.t("nightPart", { a: this.fmt(h.night_weight * 100, 0) }) : "", tops.some((t) => t.estimated) ? this.t("guessedHours") : ""].filter(Boolean).join(" ");
      return `<div class="fee"><h4>${esc(this.t(sim ? "feeInSim" : "feeIn", { a: month(Date.now(), { month: "long" }) }))}</h4><button class="big" data-e="${esc(this.e.power_fee)}">${this.money(sum ?? 0)}</button><p>${esc(how)}</p>${picture}<p class="dim">${more}</p></div>`;
    }
    /** Average power of the day's hours so far, with the present hour and its forecast. */
    hours(now, used, forecast, limit) {
      const from = this.midnight(), count = Math.round((this.midnight(1) - from) / 3600000), present = Math.floor((now - from) / 3600000);
      const data = this.stats("hours", from, null, "5minute", [this.e.power_import], ["mean"]), all = Array.from({ length: count }, () => []);
      for (const r of data?.[this.e.power_import] || []) if (r.mean !== null) all[Math.floor((r.start - from) / 3600000)]?.push(r.mean);
      const list = all.map((v, n) => (n === present ? forecast : v.length ? v.reduce((a, b) => a + b) / v.length : null));
      const top = Math.max(limit * 1.2, ...list.map((v) => v ?? 0)), h = (v) => `${Math.max(0, (v / top) * 100).toFixed(1)}%`, at = (n) => this.local(from + n * 3600000).hour;
      const twelve = this._hass.locale?.time_format === "12", short = (hour) => (twelve ? (hour % 12 ? `${hour % 12} ${hour < 12 ? "AM" : "PM"}` : 12) : hour);
      const best = list.reduce((a, v, n) => ((v ?? -1) > (list[a] ?? -1) ? n : a), present), text = this.t("hoursTop", { a: this.fmt(list[best] / 1000), b: this.hourText(at(best)) });
      const bar = (v, n) => {
        if (v === null) return "<i class=\"none\"></i>";
        const title = `title="${esc(this.hourText(at(n)))}: ${this.fmt(v / 1000)} kW"`, over = v > limit && this.power() ? "over" : "";
        return n === present ? `<i class="here ${over}" style="height:${h(v)}" ${title}><b style="height:${v > 0 ? Math.min(100, (used / v) * 100).toFixed(1) : 0}%"></b></i>` : `<i class="${over}" style="height:${h(v)}" ${title}></i>`;
      };
      const marks = Array.from({ length: count }, (_, n) => n).filter((n) => at(n) % 6 === 0 && (n === 0 || at(n) !== at(n - 1)));
      return `<h4 class="dim">${this.t("hours")}</h4><div class="daily" role="img" aria-label="${esc(text)}">${list.map(bar).join("")}<u style="bottom:${h(limit)}"><span>${this.t(this.power() ? "ceilingMark" : "limitMark", { a: this.limitText(limit) })}</span></u></div><div class="daymarks" aria-hidden="true">${marks.map((n) => `<span style="left:${((n + 0.5) / count) * 100}%">${short(at(n))}</span>`).join("")}</div>`;
    }
    limitText(limit) { return this.fmt(limit / 1000, limit % 1000 ? 1 : 0); }
    hourText(hour) { return `${this.clockText(hour)}–${this.clockText(hour + 1)}`; }
    /** What to do when the hour goes over the limit: the taught appliance that takes the most now could wait for the next hour. */
    advice(forecast, used, limit, left) {
      const minutes = Math.ceil(left / 60000), on = (this._data?.appliances || []).filter((a) => a.since && a.now >= 500).sort((a, b) => b.now - a.now)[0];
      let title = this.t("moveLoad"), text = "";
      if (on && minutes > 1) {
        const without = Math.max(used, forecast - (on.now * left) / 3600000);
        title = this.t("canWait", { n: on.name, m: minutes });
        text = `${this.t("takesMost", { a: this.kw(on.power, on.now, 1) })} ${this.t(without > limit ? "waitOver" : "waitGives", { a: this.fmt(without / 1000) })}`;
      }
      return `<div class="twins wait ${this.power() ? "" : "calm"}"><ha-icon icon="mdi:${this.power() ? "alert-outline" : "information-outline"}"></ha-icon><b>${esc(title)}</b>${text ? `<p>${esc(text)}</p>` : ""}</div>`;
    }
    /** The appliances that ran in the highest hour. Without the meter's own list they are looked up in the runs. */
    ran(from, ids) {
      const span = (a) => this.spans(a, from, from + 3600000).reduce((sum, [x, y]) => sum + y - x, 0), all = this._data?.appliances || [];
      const list = Array.isArray(ids) ? ids.map((id) => all.find((a) => a.id === id)).filter(Boolean) : all.filter((a) => span(a) >= 60000).sort((a, b) => span(b) - span(a));
      return list.length ? `<div class="drove">${list.slice(0, 3).map((a) => `<button data-e="${esc(a.power || "")}"><ha-state-icon data-i="${esc(a.power || "")}" data-icon="${esc(a.icon || "")}"></ha-state-icon><span>${esc(hyphenate(a.name))}</span></button>`).join("")}</div>` : "";
    }
    body() {
      const f = this.num(this.e.hour_forecast), a = this._hass.states[this.e.hour_forecast]?.attributes || {}, fee = this.power(), limit = fee ? fee.h.active_real_ceiling_kw * 1000 : Number(a.limit);
      if (f === null || !(limit > 0)) return `<p>${this.t("noData")}</p>`;
      const top = this._hass.states[this.e.month_peak]?.attributes || {}, peak = this.num(this.e.month_peak), when = Date.parse(top.hour_start), known = peak !== null && Number.isFinite(when), over = f > limit;
      const now = Date.now(), gone = now % 3600000, left = 3600000 - gone, used = Math.min(f, ((a.average_so_far ?? f) * gone) / 3600000), minutes = Math.ceil(left / 60000);
      const next = this.t("nextHour", { m: minutes }), room = over || fee ? next : `${this.t("roomLeft", { a: this.fmt((limit - f) / 1000) })} ${next}`;
      return `<button class="big ${over && fee ? "bad" : ""}" data-e="${esc(this.e.hour_forecast)}">${this.fmt(f / 1000)}<small>kW</small></button><p class="${over && fee ? "bad" : ""}" style="margin-top:4px">${this.t(over ? (fee ? "exceedsTop" : "exceeds") : fee ? "staysUnder" : "stays", { a: this.limitText(limit) })}</p><p class="dim" style="margin-top:4px">${room}</p>${over ? this.advice(f, used, limit, left) : ""}${this.hours(now, used, f, limit)}${fee ? this.fee(fee) : `<button class="row top" data-e="${esc(this.e.month_peak)}"><span>${this.t("monthPeak")}${known ? `<br><span class="dim">${esc(this.dateText(when))} ${esc(this.hourText(this.local(when).hour))}</span>` : ""}</span><span>${peak === null ? this.t("noPeak") : `${this.fmt(peak / 1000)} kW`}</span></button>${known ? this.ran(when, top.appliances) : ""}<p class="dim">${this.t("peakNote")}</p>`}`;
    }
  }

  const GROUPS = ["lights", "media", "heat", "farm"];
  /** Ready icons for appliances, with their names in Finnish and English. */
  const PICTURES = [["coffee-maker", "Kahvinkeitin", "Coffee maker"], ["kettle", "Vedenkeitin", "Kettle"], ["microwave", "Mikro", "Microwave"], ["stove", "Liesi tai uuni", "Cooker or oven"], ["pizza", "Pizzauuni", "Pizza oven"], ["grill", "Sähkögrilli", "Electric grill"], ["toaster-oven", "Paahdin", "Toaster"], ["fridge", "Jääkaappi", "Fridge"], ["snowflake", "Pakastin", "Freezer"], ["dishwasher", "Astianpesukone", "Dishwasher"], ["washing-machine", "Pyykinpesukone", "Washing machine"], ["tumble-dryer", "Kuivausrumpu", "Tumble dryer"], ["hanger", "Kuivauskaappi", "Drying cabinet"], ["iron", "Silitysrauta", "Iron"], ["hair-dryer", "Hiustenkuivaaja", "Hair dryer"], ["vacuum", "Pölynimuri", "Vacuum cleaner"], ["robot-vacuum", "Robotti-imuri", "Robot vacuum"], ["radiator", "Kiuas", "Sauna heater"], ["radiator-disabled", "Sähköpatteri", "Electric radiator"], ["hot-tub", "Palju", "Hot tub"], ["bathtub", "Poreamme", "Whirlpool bath"], ["pool", "Uima-allas", "Swimming pool"], ["shower", "Suihku", "Shower"], ["water-boiler", "Lämminvesivaraaja", "Water heater"], ["heat-pump", "Lämpöpumppu", "Heat pump"], ["air-conditioner", "Ilmalämpöpumppu", "Air conditioner"], ["heating-coil", "Lattialämmitys", "Floor heating"], ["snowflake-melt", "Sulatuskaapeli", "Heating cable"], ["fan", "Tuuletin", "Fan"], ["hvac", "Ilmanvaihtokone", "Ventilation unit"], ["water-minus", "Ilmankuivain", "Dehumidifier"], ["pump", "Pumppu", "Pump"], ["water-pump", "Vesipumppu", "Water pump"], ["car-electric", "Sähköauto", "Electric car"], ["engine", "Moottorinlämmitin", "Engine heater"], ["ev-station", "Latausasema", "Charging station"], ["home-battery", "Akku", "Battery"], ["lightbulb-group", "Valot", "Lights"], ["post-lamp", "Pihavalot", "Outdoor lights"], ["pine-tree", "Joulukuusi", "Christmas tree"], ["television", "Televisio", "Television"], ["theater", "Kotiteatteri", "Home theatre"], ["desktop-tower-monitor", "Tietokone", "Computer"], ["server", "Palvelin", "Server"], ["router-network", "Verkkolaitteet", "Network devices"], ["saw-blade", "Saha", "Saw"], ["tools", "Työkalut", "Tools"], ["circular-saw", "Sähkötyökalut", "Power tools"], ["flare", "Hitsauskone", "Welder"], ["robot-mower", "Robottiruohonleikkuri", "Robot mower"], ["greenhouse", "Kasvihuone", "Greenhouse"], ["cow", "Maatila", "Farm"], ["tractor", "Traktori", "Tractor"], ["robot-industrial", "Lypsyrobotti", "Milking robot"], ["barley", "Viljankuivuri", "Grain dryer"], ["fence-electric", "Sähköpaimen", "Electric fence"], ["power-socket-eu", "Pistorasia", "Socket"], ["help-circle", "Tuntematon", "Unknown"]];
  const RECENT = 600000; // an appliance that has just stopped stays in the list for ten minutes
  /** Soft hyphens before a consonant and a vowel, as Finnish divides words, so that a long name fits under an icon. */
  const hyphenate = (name) => name.replace(/[a-zåäö]{10,}/gi, (word) => word.replace(/(?<=.{3})(?=[bcdfghjklmnpqrstvwxz][aeiouyåäö].{2})/gi, "\u00AD"));
  const NAMES = ["sauna", "pump", "water", "stove", "car", "kettle", "dish", "wash", "dryer"];
  class Appliances extends Learned {
    static key = "appl";
    started() {
      // The minutes go on, and an appliance leaves the list, also when nothing new comes from the meter
      this._clock = setInterval(() => { if (!this._view && !this._data?.lesson && this._tab !== "past" && (this._data?.strangers.length || this._data?.appliances.some((a) => this.shows(a) || this._listed?.has(a.id)))) this.paint(); }, 30000);
    }
    async send(action, more = {}) {
      this._error = false;
      if (action === "teach" || action === "add_parts") this._mine = true;
      try {
        await this._hass.callWS({ type: "sahkotaulu/appliances/act", device_id: this._subscribed, action, ...more });
        this._view = null;
        this._drafts = {};
        if (action === "confirm" || action === "name" || action.startsWith("link")) this.feel("success");
      } catch { this._error = true; this.feel("failure"); }
      this.paint();
    }
    /** Buttons say what to do as "command" or "command:id". */
    act(what) {
      const [cmd, arg] = what.split(/:(.*)/s), view = this._view;
      if (cmd === "new" || cmd === "plus" || cmd === "icons" || cmd === "other" || cmd === "rename" || cmd === "group" || cmd === "add" || cmd === "move" || cmd === "one") { this._view = { cmd, id: arg }; this._drafts = {}; }
      else if (cmd === "entities") { this._view = { cmd, id: arg, name: view.name, picked: new Set() }; this._drafts = {}; }
      else if (cmd === "rate") { const part = this.partOf(arg); this._view = { cmd, id: arg }; this._drafts = { watts: String(part?.rated ?? "") }; }
      else if (cmd === "oneof") { this._view = { cmd, id: arg }; this._drafts = { name: this.choices().find((c) => c.id === arg)?.short || "" }; }
      else if (cmd === "addone") return this.addOne();
      else if (cmd === "saverate") return this.rated();
      else if (cmd === "note") { this._view = { cmd, id: arg }; this._drafts = { note: this._data.appliances.find((a) => a.id === arg)?.note || "" }; }
      else if (cmd === "savenote") return this.send("note", { load_id: view.id, note: this.shadowRoot.querySelector("textarea").value });
      else if (cmd === "delnote") return this.send("note", { load_id: view.id, note: "" });
      else if (cmd === "toggle") { const p = view.picked; if (!p.delete(arg)) p.add(arg); }
      else if (cmd === "gather") return this.gather();
      else if (cmd === "settings") return openSettings();
      else if (cmd === "muted") this._muted = !this._muted;
      else if (cmd === "twins") this._twins = this._twins === arg ? null : arg;
      else if (cmd === "tab") this._tab = arg;
      else if (cmd === "day") this._offset = Math.min(0, Math.max(-7, (this._offset || 0) + Number(arg)));
      else if (cmd === "lane") { this._lane = this._lane === arg ? null : arg; this._view = null; }
      else if (cmd === "part") this._part = this._part === arg ? null : arg;
      else if (cmd === "back") this._view = null;
      else if (cmd === "open") this._open = this._open === arg ? null : arg;
      else if (cmd === "sure") this._view = { cmd, id: arg };
      else if (cmd === "submit") return this.named(this.shadowRoot.querySelector("input").value);
      else if (cmd === "pick") return this.named(this.t(arg), arg === "stove");
      else if (cmd === "teachparts") return arg ? this.send("add_parts", { load_id: arg }) : this.send("teach", { name: view.name, parts: true });
      else if (cmd === "into") return this.send("join", { load_id: view.id, to: arg });
      else if (cmd === "same") return this.send("merge", { load_id: view.id, to: arg });
      else if (cmd === "swap") { const to = this._data.appliances.find((a) => a.id === arg)?.swap; if (!to) return; this._open = to; return this.send("swap", { load_id: arg, to }); }
      else if (cmd === "from") return this.send("join", { load_id: arg, to: view.id });
      else if (cmd === "link" || cmd === "linksame" || cmd === "notsame") { const m = this._data.meter; return m ? this.send({ link: "link", linksame: "link_same", notsame: "not_same" }[cmd], { load_id: m.load, to: m.entity }) : undefined; }
      else if (cmd === "ispart") { const q = this._data.questions[0]; return this.send("join", { load_id: q.id, to: q.part_of.id }); }
      else if (cmd === "icon") return this.send("icon", { load_id: view.id, ...(arg ? { icon: arg } : {}) });
      else if (cmd === "again") return this.send("teach", { name: this._data.lesson.name });
      else if (cmd === "guess") { const q = this._data.questions[0]; return this.send("name", { load_id: q.id, name: this.t(q.guess) }); }
      else return this.send(cmd, arg ? { load_id: arg } : {});
      this._error = false;
      this.paint();
      if (view !== this._view && this._view) this.focusOn(this.shadowRoot.querySelector("[data-first]"));
    }
    named(name, parts = false) {
      const { cmd, id } = this._view || {};
      if (!name.trim()) return;
      if (cmd === "group") {
        this._view = { cmd: "add", name: name.trim() };
        this._drafts = {};
        this.paint();
        return this.focusOn(this.shadowRoot.querySelector("[data-first]"));
      }
      this.send({ new: "teach", other: "name", rename: "rename" }[cmd], { name: name.trim(), ...(id ? { load_id: id } : {}), ...(parts && cmd === "new" ? { parts: true } : {}) });
    }
    /** Power sensors, and lights and switches whose device does not measure its power. */
    choices() {
      const hass = this._hass, states = Object.values(hass.states), own = (id) => hass.entities?.[id];
      const taken = new Set(this._data.appliances.flatMap((a) => a.parts.map((p) => p.entity)));
      const ok = (s) => own(s.entity_id)?.platform !== DOMAIN && !own(s.entity_id)?.hidden;
      const sensors = states.filter((s) => s.entity_id.startsWith("sensor.") && s.attributes.device_class === "power" && ok(s));
      const measured = new Set(sensors.map((s) => own(s.entity_id)?.device_id).filter(Boolean));
      const plain = states.filter((s) => /^(light|switch)\./.test(s.entity_id) && ok(s) && !own(s.entity_id)?.entity_category && !measured.has(own(s.entity_id)?.device_id));
      const short = (s, all) => { const d = own(s.entity_id)?.device_id; return d && all.filter((x) => own(x.entity_id)?.device_id === d).length === 1 ? this.deviceName(d) : ""; };
      return [...plain, ...sensors].filter((s) => !taken.has(s.entity_id)).map((s) => { const sensor = s.entity_id.startsWith("sensor."), name = this.nameOf(s.entity_id); return { id: s.entity_id, name, sensor, short: (short(s, sensor ? sensors : plain) || name).slice(0, 60).trim() }; }).sort((a, b) => a.sensor - b.sensor || a.name.localeCompare(b.name));
    }
    /** The name of a device without its maker. One channel of many is called by its own name instead. */
    deviceName(id) {
      const d = this._hass.devices?.[id], name = (d?.name_by_user || d?.name || "").trim(), maker = d?.manufacturer ? `${d.manufacturer.toLowerCase()} ` : "";
      const bare = maker && name.toLowerCase().startsWith(maker) ? name.slice(maker.length).trim() : name;
      return bare && bare[0].toUpperCase() + bare.slice(1);
    }
    /** One appliance from Home Assistant. Those that measure their power go first. */
    single() {
      const list = this.choices().sort((a, b) => b.sensor - a.sensor || a.short.localeCompare(b.short));
      if (!list.length) return `<h3>${this.t("pickOne")}</h3><p>${this.t("noneOne")}</p>${this.button("back", this.t("back"))}`;
      const rows = list.map((c) => { const w = c.sensor ? this.num(c.id) : null; return `<button data-h="oneof:${esc(c.id)}" data-n="${esc(`${c.short} ${c.name}`.toLowerCase())}"><ha-state-icon data-i="${esc(c.id)}"></ha-state-icon><span>${esc(c.short)}${c.name === c.short ? "" : `<span class="dim">${esc(c.name)}</span>`}</span><span>${w === null ? "" : this.watt(w)}</span></button>`; }).join("");
      return `<h3>${this.t("pickOne")}</h3><p class="dim">${this.t("oneHow")}</p><form style="margin-top:12px"><input data-k="find" data-first type="search" placeholder="${this.t("find")}" aria-label="${this.t("find")}"></form><div class="loads scroll">${rows}</div>${this.button("back", this.t("back"))}`;
    }
    /** The name of the chosen appliance, and the power of a light or a switch, which does not tell it. */
    singleName() {
      const { id } = this._view, sensor = id.startsWith("sensor.");
      const watts = sensor ? "" : `<label style="display:block;margin-top:12px">${this.t("oneWatts")}<input data-k="watts" type="number" inputmode="decimal" min="1" max="30000" step="any" style="margin-top:6px"></label>`;
      return `<h3>${esc(this.nameOf(id))}</h3><form style="margin-top:14px"><label>${this.t("oneName")}<input data-k="name" data-first maxlength="60" style="margin-top:6px"></label>${watts}</form><p class="dim">${this.t(sensor ? "oneMeas" : "wattsHow")}</p>${this.button("addone", this.t("oneAdd"), "go")}<div class="duo">${this.button("one", this.t("oneOther"))}${this.button("back", this.t("back"))}</div>`;
    }
    addOne() {
      const { id } = this._view, field = (k) => this.shadowRoot.querySelector(`[data-k="${k}"]`), name = field("name").value.trim(), input = field("watts"), watts = Number(input?.value);
      if (!name) return this.focusOn(field("name"));
      if (input && !(watts >= 1 && watts <= 30000)) return this.focusOn(input);
      this.send("gather", { name, entities: { [id]: input ? watts : null } });
    }
    gather() {
      const { id, name, picked } = this._view, input = this.shadowRoot.querySelector('[data-k="watts"]'), watts = Number(input?.value);
      if (!picked.size) return;
      if (input && !(watts >= 1 && watts <= 30000)) return this.focusOn(input);
      this.send("gather", { ...(id ? { load_id: id } : { name }), entities: Object.fromEntries([...picked].map((e) => [e, e.startsWith("sensor.") ? null : watts])) });
    }
    partOf(id) { return this._data.appliances.flatMap((a) => a.parts).find((p) => p.id === id); }
    rated() {
      const input = this.shadowRoot.querySelector('[data-k="watts"]'), watts = Number(input.value);
      if (!(watts >= 1 && watts <= 30000)) return this.focusOn(input);
      this.send("rate", { load_id: this._view.id, watts });
    }
    /** The power of a light or a switch, which does not tell it. */
    rater() {
      const part = this.partOf(this._view.id);
      if (!part) return this.button("back", this.t("back"));
      return `<h3>${esc(this.t("rateFor", { a: this.partName(part, 0) }))}</h3><form style="margin-top:14px"><label>${this.t("watts")}<input data-k="watts" data-first type="number" inputmode="decimal" min="1" max="30000" step="any" style="margin-top:6px"></label></form><p class="dim">${this.t("rateHow")}</p>${this.button("saverate", this.t("save"), "go")}${this.button("back", this.t("back"))}`;
    }
    picker() {
      const { id, name, picked } = this._view, list = this.choices(), title = id ? this._data.appliances.find((a) => a.id === id)?.name : name;
      if (!list.length) return `<h3>${esc(title)}</h3><p>${this.t("noneHere")}</p>${this.button("back", this.t("back"))}`;
      const rows = list.map((c) => `<button data-h="toggle:${esc(c.id)}" data-n="${esc(c.name.toLowerCase())}" aria-pressed="${picked.has(c.id)}"><span class="tick"></span><span>${esc(c.name)}</span><span>${c.sensor ? this.t("meas") : ""}</span></button>`).join("");
      const ask = [...picked].some((e) => !e.startsWith("sensor."));
      return `<h3>${esc(title)}</h3><p>${this.t("pickParts")}</p><form style="margin-top:12px"><input data-k="find" data-first type="search" placeholder="${this.t("find")}" aria-label="${this.t("find")}"></form><div class="loads scroll">${rows}</div>${ask ? `<label>${this.t("watts")}<input data-k="watts" type="number" inputmode="decimal" min="1" max="30000" step="any" style="margin-top:6px"></label><p class="dim" style="margin:6px 0 8px">${this.t("wattsHow")}</p>` : ""}${picked.size ? this.button("gather", this.t("addN", { n: picked.size }), "go") : ""}${this.button("back", this.t("back"))}`;
    }
    /** How to add parts to an appliance, or to a new group that has only a name so far. */
    ways() {
      const { id, name } = this._view, a = id ? this._data.appliances.find((x) => x.id === id) : { name };
      if (!a) return "";
      const way = (what, key, first = "") => `<button data-h="${what}${id ? `:${id}` : ""}" ${first}>${this.t(key)}<span class="dim">${this.t(`${key}How`)}</span></button>`;
      return `<h3>${esc(this.t("addTo", { a: a.name }))}</h3><div class="ways">${way("teachparts", "byMeter", "data-first")}${way("entities", "byEntity")}${id && this._data.appliances.length > 1 ? way("move", "byMove") : ""}</div>${this.button("back", this.t("back"))}`;
    }
    mover() {
      return `<h3>${this.t("whichMove")}</h3><p class="dim">${this.t("byMoveHow")}</p><div class="chips">${this._data.appliances.filter((a) => a.id !== this._view.id).map((a, i) => `<button data-h="from:${a.id}" ${i ? "" : "data-first"}>${esc(a.name)}</button>`).join("")}</div>${this.button("back", this.t("back"))}`;
    }
    partName(p, i) { return p.name || (p.entity ? this.nameOf(p.entity) : this.t("part", { n: i + 1 })); }
    partList(a, admin) {
      return `<div class="parts">${a.parts.map((p, i) => {
        const now = p.entity ? (p.now === null ? this.t("unknown") : p.on ? `${p.rated ? this.t("about", { a: this.watt(p.now) }) : this.watt(p.now)}` : this.t("partOff")) : this.t(p.on ? "partOn" : "partOff");
        const what = p.rated ? `<br><span class="dim">${this.t("ratedOn", { a: this.watt(p.rated) })}</span>` : p.entity ? "" : `<br><span class="dim">${this.onPhases(p.watts)}${this.t("about", { a: this.watt(p.watts.reduce((x, y) => x + y, 0)) })}</span>`;
        const edit = admin && this._part === p.id ? `<div class="duo">${p.entity ? `<ha-button appearance="filled" variant="brand" data-e="${esc(p.entity)}">${this.t("details")}</ha-button>` : ""}${p.rated ? this.button(`rate:${p.id}`, this.t("rate")) : ""}${this.button(`rename:${p.id}`, this.t("rename"))}${a.parts.length > 1 ? this.button(`forget:${p.id}`, this.t("forget")) : ""}</div>` : "";
        return `<button ${admin ? `data-h="part:${p.id}" aria-expanded="${this._part === p.id}"` : p.entity ? `data-e="${esc(p.entity)}"` : ""}><span>${esc(this.partName(p, i))}${what}</span><span class="${p.on ? "on" : "dim"}">${now}</span></button>${edit}`;
      }).join("")}</div>`;
    }
    /** How much of today has passed, from 0 to 1. */
    dayShare() { const from = this.midnight(0); return (Date.now() - from) / (this.midnight(1) - from); }
    /** The runs of a day on a line. On today `now` marks the present moment, and the coming part is paler. */
    track(spans, from, to, now, colour) {
      const w = to - from;
      return `<span class="lined ${now === null ? "" : "today"}" style="--n:${(now ?? 0) * 100}%"><span class="track" style="--c:${colour}">${spans.map(([a, b]) => `<i style="left:${((a - from) / w) * 100}%;width:${((b - a) / w) * 100}%"></i>`).join("")}</span></span>`;
    }
    /** The hours under the lines. On today the time stands among them in place of an hour that is too near. */
    hours(now, width) {
      const clock = this.local(Date.now()), time = now === null ? "" : this.timeText(clock.hour, clock.minute), wide = Math.max(180, width), half = time.length * 3.5 + 8;
      const free = (h) => now === null || now * wide + half < (h / 24) * wide - 4 || now * wide - half > (h / 24) * wide + this.clockText(h).length * 7 + 4;
      const mark = now === null ? "" : `<b style="left:clamp(${half}px,${now * 100}%,calc(100% - ${half}px))">${time}</b>`;
      return `<div class="hours" aria-hidden="true">${[0, 6, 12, 18].map((h) => `<span>${free(h) ? this.clockText(h) : ""}</span>`).join("")}${mark}</div>`;
    }
    /** The latest days on which a new appliance has run, a line for each. */
    latest(q) {
      const load = this._data.unknown.find((u) => u.id === q.id) || q, days = [];
      for (let o = 0; o >= -8 && days.length < 4; o--) {
        const from = this.midnight(o), to = this.midnight(o + 1), spans = this.spans(load, from, to);
        if (spans.length) days.push({ o, from, to, spans });
      }
      if (!days.length) return "";
      const name = ({ o, from }) => (o === 0 ? this.t("today") : o === -1 ? this.t("yesterday") : this.dateText(from + 43200000));
      const now = days[0].o === 0 ? this.dayShare() : null;
      return `<div class="days">${days.map((d) => `<span class="dim">${name(d)}</span><span role="img" aria-label="${esc(this.times(d.spans))}">${this.track(d.spans, d.from, d.to, d.o === 0 ? now : null, STRANGE)}</span>`).join("")}${this.hours(now, (this.offsetWidth || 360) - 34 - 90)}</div>`;
    }
    past() {
      const o = this._offset || 0, from = this.midnight(o), to = this.midnight(o + 1), admin = !!this._hass.user?.is_admin;
      const title = o === 0 ? this.t("today") : o === -1 ? this.t("yesterday") : this.dateText(from + 43200000);
      const pager = `<div class="pager"><button data-h="day:-1" aria-label="${this.t("prev")}" ${o <= -7 ? "disabled" : ""}>‹</button><span aria-live="polite">${title}</span><button data-h="day:1" aria-label="${this.t("next")}" ${o >= 0 ? "disabled" : ""}>›</button></div>`;
      const groups = this._data.appliances.filter((a) => a.parts.length && a.energy).map((a) => a.energy), data = this.day(o, groups);
      const sum = (rows) => (rows || []).reduce((a, x) => a + x.kwh, 0);
      const row = (x, name, kwh) => {
        const spans = this.spans(x, from, to), hours = spans.reduce((a, [b, c]) => a + c - b, 0) / 3600000;
        return { x, name, spans, hours, kwh: kwh ?? (x.total * hours) / 1000 };
      };
      const known = this._data.appliances.map((a) => row(a, a.name, a.parts.length ? sum(data?.others[a.energy]) : undefined)).filter((l) => l.spans.length).sort((a, b) => b.kwh - a.kwh);
      const all = this._data.unknown.map((u) => row(u, this.t("unknownIs", { a: this.watt(u.total) }))).filter((l) => l.spans.length).sort((a, b) => b.kwh - a.kwh);
      const strange = all.filter((l, i) => i < 12 && (l.kwh >= 0.1 || l.spans.length > 2)), brief = all.length - strange.length;
      const add = (list) => list.reduce((a, l) => a + l.kwh, 0), k = add(known), u = add(all), rows = data?.main || [];
      // The lowest tenth of the five-minute powers: what the home uses all the time
      const low = rows.map((x) => x.kwh * 12000).sort((a, b) => a - b)[Math.floor(rows.length / 10)] || 0;
      const whole = sum(rows), base = Math.min((low * rows.length) / 12000, Math.max(0, whole - k - u)), small = Math.max(0, whole - k - u - base);
      const about = (kwh) => this.t("about", { a: `${this.fmt(kwh)} kWh` });
      const colour = { base: "var(--state-inactive-color,#9e9e9e)", known: "var(--buy)", new: STRANGE, small: "color-mix(in srgb,var(--state-inactive-color,#9e9e9e) 45%,transparent)" };
      const shares = [["base", base], ["known", k], ["new", u], ["small", small]].filter(([, v]) => v > 0);
      const kind = (key, kwh) => `<div class="kind" style="--c:${colour[key]}"><span>${this.t(`${key}Use`)}</span><span>${about(kwh)}</span></div>`;
      const now = o === 0 ? this.dayShare() : null, ticks = this.hours(now, (this.offsetWidth || 360) - 34);
      const lane = (l, key) => {
        const n = l.spans.length, open = this._lane === l.x.id;
        const text = `<span class="top"><span>${esc(l.name)}<br><span class="dim">${l.x.parts?.length ? "" : this.onPhases(l.x.watts)}${n > 1 ? this.t("times", { n }) : this.t("once").toLowerCase()}, ${this.span(l.hours * 3600)}${l.x.since && o === 0 ? `, ${this.t("still")}` : ""}</span></span><span>${about(l.kwh)}</span></span>`;
        const track = this.track(l.spans, from, to, now, colour[key]);
        const sure = this._view?.cmd === "sure" && this._view.id === l.x.id;
        const edit = sure
          ? `<p style="margin:8px 0 4px" role="status">${this.t("dropHow")}</p><div class="duo">${this.button(`forget:${l.x.id}`, this.t("forgetSure"))}${this.button("back", this.t("back"))}</div>`
          : `<div class="duo">${this.button(`other:${l.x.id}`, this.t("nameIt"), "go")}${l.x.hidden ? "" : this.button(`ignore:${l.x.id}`, this.t("dunno"))}${this.button(`mute:${l.x.id}`, this.t("mute"))}${this.button(`sure:${l.x.id}`, this.t("forget"))}</div>`;
        const more = open ? `<div class="more"><p class="dim" style="margin:0 0 4px">${this.times(l.spans.slice(-12))}</p>${key === "new" && admin ? edit : ""}</div>` : "";
        return `<button class="lane" data-h="lane:${l.x.id}" aria-expanded="${open}">${text}${track}</button>${more}`;
      };
      const none = !known.length && !all.length ? `<p class="dim">${this.t("nothingRan")}</p>` : "";
      const bar = whole > 0 ? `<b class="big">${this.fmt(whole)}<small>kWh</small></b><div class="shares" aria-hidden="true">${shares.map(([key, v]) => `<i style="--c:${colour[key]};flex:${v}"></i>`).join("")}</div>` : data === undefined ? this.waiting(data) : "";
      return `${pager}${bar}${none}${strange.length || u ? `${kind("new", u)}${strange.map((l) => lane(l, "new")).join("")}${strange.length ? ticks : ""}${brief ? `<p class="dim">${this.t(brief > 1 ? "briefs" : "briefOne", { n: brief })}</p>` : ""}` : ""}${known.length ? `${kind("known", k)}${known.map((l) => lane(l, "known")).join("")}${ticks}` : ""}${whole > 0 ? `${kind("base", base)}<p class="dim" style="margin:2px 0 0 22px">${this.t("baseAll", { a: this.fmt(low, 0) })}</p>${kind("small", small)}<p class="dim" style="margin:2px 0 0 22px">${this.t("smallHow", { a: this.fmt(this._data.smallest, 0) })}${this._data.background.length ? ` ${this.t("mutedToo")}` : ""}</p>` : ""}<p class="dim">${this.t("pastNote")}</p>`;
    }
    round({ name, parts, expired, familiar, first }) {
      const on = parts.findLastIndex((p) => p.on), n = (i) => this.t("part", { n: first + i });
      const [head, text] = expired && !parts.length ? ["noStep", "noStepWhy"] : expired ? ["breakIn", "breakHow"] : familiar ? ["partKnown", "partOffNow"] : on >= 0 ? ["partFound", "partOffNow"] : parts.length ? ["nextPart", "nextPartHow"] : ["firstPart", "firstPartHow"];
      const rows = parts.map((p, i) => `<div class="found"><span>${n(i)}<br><span class="dim">${this.names(this.phasesOf(p.watts))}${p.similar ? `. ${esc(this.t("mixes", { a: p.similar }))}` : ""}</span></span><span class="${p.on ? "on" : ""}">${this.watt(p.watts.reduce((x, y) => x + y, 0))}</span></div>`).join("");
      return `<div aria-live="polite"><h3>${esc(this.t(head, { a: name, n: first + on }))}</h3><p>${this.t(text)}</p></div>${rows ? `<div style="margin-top:12px">${rows}</div>` : ""}<div style="margin-top:12px">${expired ? this.button("go_on", this.t(parts.length ? "goOn" : "again"), parts.length ? "" : "go") : ""}${parts.length ? this.button("confirm", this.t("ready"), "go") : ""}${this.button("cancel", this.t("back"))}</div>`;
    }
    phasesOf(watts) { const top = Math.max(...watts); return PHASES.filter((_, n) => watts[n] > 0.1 * top); }
    /** The phases at the start of a line of facts. All three go without saying, to save room. */
    onPhases(watts) { const p = this.phasesOf(watts); return p.length === PHASES.length ? "" : `${this.names(p)}, `; }
    kilo(watts) { return `${this.fmt(watts.reduce((a, b) => a + b, 0) / 1000)}<small>kW</small>`; }
    history(q) {
      const mid = (list) => [...list].sort((a, b) => a - b)[list.length >> 1];
      // Start times on a clock have no middle, so look for the hour that most runs are close to
      const at = q.runs.map(([start]) => { const p = this.local(start * 1000); return p.hour + p.minute / 60; });
      const near = (h) => at.filter((x) => Math.min(Math.abs(x - h), 24 - Math.abs(x - h)) <= 1.5).length;
      const best = at.reduce((a, b) => (near(b) > near(a) ? b : a), at[0]), usual = near(best) >= 0.7 * at.length;
      const n = q.runs.length >= 100 ? this.t("least", { n: 100 }) : q.runs.length;
      return this.t(usual ? "ranAt" : "ran", { n, h: this.clockText(Math.round(best)), d: this.span(mid(q.runs.map((r) => r[1]))), p: this.names(this.phasesOf(q.watts)) });
    }
    button(what, text, style = "") { return `<ha-button class="${style}" appearance="${style ? "accent" : what === "back" || what === "cancel" ? "plain" : "filled"}" variant="${what.startsWith("forget") ? "danger" : "brand"}" data-h="${esc(what)}">${esc(text)}</ha-button>`; }
    chooser() {
      const { cmd, id } = this._view, title = { rename: "rename", group: "groupName" }[cmd] || "which", list = cmd === "group" ? GROUPS : NAMES;
      const wholes = cmd === "other" && this._data.appliances.length ? `<p style="font-weight:500">${this.t("orPart")}</p><div class="chips">${this._data.appliances.map((a) => `<button data-h="into:${a.id}">${esc(a.name)}</button>`).join("")}</div>` : "";
      // An unknown load on the same phases and with about the same power may be a known appliance
      const it = cmd === "other" && [...this._data.unknown, ...this._data.questions].find((u) => u.id === id), sum = (x) => x.watts.reduce((a, b) => a + b, 0);
      const like = it ? this._data.appliances.filter((a) => !a.parts.length && String(this.phasesOf(a.watts)) === String(this.phasesOf(it.watts)) && sum(a) < 1.6 * sum(it) && sum(it) < 1.6 * sum(a)) : [];
      const same = like.length ? `<p style="font-weight:500">${this.t("sameAs")}</p><div class="chips">${like.map((a) => `<button data-h="same:${a.id}">${esc(a.name)}</button>`).join("")}</div><p style="font-weight:500">${this.t("orNew")}</p>` : "";
      const chips = cmd === "rename" && !this._data.appliances.some((a) => a.id === id) ? "" : `<div class="chips">${list.map((k, i) => `<button data-h="pick:${k}" ${i ? "" : "data-first"}>${this.t(k)}</button>`).join("")}</div>`;
      return `<h3>${this.t(title)}</h3>${same}${chips}<form${chips ? "" : ' style="margin-top:14px"'}><input data-k="name" ${chips ? "" : "data-first"} maxlength="60" placeholder="${this.t("ownName")}" aria-label="${this.t("ownName")}"></form>${wholes}${this.button("submit", this.t("go"), "go")}${this.button("back", this.t("back"))}${cmd === "new" ? `<p>${this.t("offFirst")}</p><p class="dim">${this.t("howBig")}</p><p class="dim">${this.t("smaller")}</p>${this.button("one", this.t("byEntity"))}` : ""}`;
    }
    lesson({ name, watts, expired, similar }) {
      if (expired) return `<h3>${this.t("noStep")}</h3><p>${this.t("noStepWhy")}</p>${this.button("again", this.t("again"), "go")}${this.button("cancel", this.t("back"))}`;
      if (!watts) return `<h3 aria-live="polite">${esc(this.t("turnOn", { a: name }))}</h3><p>${this.t("waitStep")}</p>${this.button("cancel", this.t("back"))}`;
      const fuse = this.fuse(), amps = this.three("current");
      const strips = PHASES.map((_, n) => { const add = Math.max(0, watts[n]) / VOLT; return this.strip(n, Math.max(0, Math.abs(amps[n] ?? add) - add), add, fuse || 25, "div", "", false, `+${this.fmt(add)} A`); }).join("");
      return `<div aria-live="polite"><b class="big">+${this.kilo(watts)}</b><p style="margin:6px 0 18px">${esc(this.t("started", { a: name, p: this.names(this.phasesOf(watts)) }))}</p></div><div class="phases cmp">${strips}</div>${similar ? `<p>${esc(this.t("mixes", { a: similar }))}</p>` : ""}<div style="margin-top:12px">${this.button("confirm", this.t("isThis", { a: name }), "go")}<div class="duo">${this.button("again", this.t("again"))}${this.button("cancel", this.t("back"))}</div></div>`;
    }
    question(q) {
      if (q.part_of) return `<div class="ask"><h3>${this.t("foundNew")}</h3><b class="big">${this.kilo(q.watts)}</b><p>${this.history(q)}</p>${this.latest(q)}<p style="font-weight:500">${esc(this.t("isPart", { a: q.part_of.name }))}</p>${this.button("ispart", this.t("yesPart", { a: q.part_of.name }), "go")}<div class="duo">${this.button(`other:${q.id}`, this.t("otherOne"))}${this.button(`ignore:${q.id}`, this.t("dunno"))}</div></div>`;
      return `<div class="ask"><h3>${this.t("foundNew")}</h3><b class="big">${this.kilo(q.watts)}</b><p>${this.history(q)}</p>${this.latest(q)}<p style="font-weight:500">${this.t("what")}</p>${q.guess ? this.button("guess", this.t(q.guess), "go") : ""}<div class="duo">${this.button(`other:${q.id}`, this.t(q.guess ? "otherOne" : "go"), q.guess ? "" : "go")}${this.button(`ignore:${q.id}`, this.t("dunno"))}</div></div>`;
    }
    /** A big unknown load that is on right now, so that it can be named while the user knows what it is. */
    stranger(u) {
      const time = u.since ? `, ${this.span(Date.now() / 1000 - u.since)}` : "";
      return `<div class="ask"><h3>${this.t(u.since ? "strangerOn" : "strangerOff")}</h3><b class="big">${this.kilo(u.watts)}</b><p>${this.names(this.phasesOf(u.watts))}${time}</p><p style="font-weight:500">${this.t("what")}</p><div class="duo">${this.button(`other:${u.id}`, this.t("nameIt"), "go")}${this.button(`ignore:${u.id}`, this.t("dunno"))}</div></div>`;
    }
    /** A power meter of Home Assistant that told of the same run as the meter of the home. */
    ownMeter({ entity, name, icon, now, load, known, load_watts, watts, run, metered, same }) {
      const start = Math.min(run[0], metered[0]), end = Math.max(run[0] + run[1], metered[0] + metered[1]), room = Math.max(300, 0.5 * (end - start));
      const from = start - room, to = end + room, step = [300, 600, 900, 1800, 3600, 7200, 10800, 21600].find((s) => (to - from) / s <= 4) || 43200, at = (t) => ((t - from) / (to - from)) * 100;
      const row = (text, power, [a, length], colour) => `<div><span>${esc(text)}</span><span>${this.watt(power)}</span><span class="track" style="--c:${colour}"><i style="left:${at(a)}%;width:${at(a + length) - at(a)}%"></i></span></div>`;
      const ticks = [];
      // Whole hours of the local clock, also where the offset is not a whole hour
      const p = this.local(from * 1000), past = (p.hour * 3600 + p.minute * 60 + (from % 60)) % step;
      for (let t = from - past + step; t < to; t += step) { const q = this.local(t * 1000 + 500); if (at(t) > 9 && at(t) < 91) ticks.push(`<span style="left:${at(t)}%">${this.timeText(q.hour, q.minute)}</span>`); }
      const why = known ? this.t("ownMeterRun", { a: known }) : this.t("ownMeterNew"), how = this.t(!known ? "linkNewHow" : same ? "linkSameHow" : "linkHow", { a: known, b: name });
      const other = this.button("notsame", this.t("notSame"));
      return `<div class="ask"><h3>${this.t("ownMeter")}</h3><div class="mine">${icon ? `<ha-icon icon="${esc(icon)}"></ha-icon>` : `<ha-icon icon="mdi:power-socket-eu"></ha-icon>`}<span><b>${esc(name)}</b><br><span class="dim">${now === null ? this.t("ownMeterIdle") : this.t("ownMeterNow", { a: this.watt(now) })}</span></span></div><p>${esc(why)}</p><div class="both">${row(known ? this.t("cardSaid", { a: known }) : this.t("cardNew"), load_watts, run, "var(--state-inactive-color,#9e9e9e)")}${row(this.t("meterSaid", { a: name }), watts, metered, "var(--accent)")}<div class="ticks" aria-hidden="true">${ticks.join("")}</div></div><p class="dim">${esc(how)}</p>${same ? this.button("linksame", this.t("linkMeter"), "go") + other : `${this.button("link", this.t("link", { a: name }), "go")}<div class="duo">${known ? this.button("linksame", this.t("isKnown", { a: known })) : ""}${other}</div>`}</div>`;
    }
    /** What to add: an appliance to teach, a group, or an appliance that Home Assistant already has. */
    adder() {
      const way = (what, name, how, first = "") => `<button data-h="${what}" ${first}>${this.t(name)}<span class="dim">${this.t(how)}</span></button>`;
      return `<h3>${this.t("plusWhat")}</h3><div class="ways" style="margin-top:12px">${way("new", "teach", "newHow", "data-first")}${way("group", "group", "groupHow")}${way("one", "byEntity", "oneHow")}</div>${this.button("back", this.t("back"))}`;
    }
    icons() {
      const a = this._data.appliances.find((x) => x.id === this._view.id), fi = lang(this._hass) === "fi";
      if (!a) return this.button("back", this.t("back"));
      const chosen = Math.max(0, PICTURES.findIndex(([icon]) => a.icon === `mdi:${icon}`));
      return `<h3>${esc(this.t("iconFor", { a: a.name }))}</h3><div class="idle pics">${PICTURES.map(([icon, finnish, english], i) => `<button data-h="icon:mdi:${icon}" aria-pressed="${a.icon === `mdi:${icon}`}" ${i === chosen ? "data-first" : ""}><ha-icon icon="mdi:${icon}"></ha-icon><span>${esc(hyphenate(fi ? finnish : english))}</span></button>`).join("")}</div>${a.own_icon ? this.button("icon", this.t("autoIcon")) : ""}${this.button("back", this.t("back"))}`;
    }
    /** Free text of the user about an appliance. */
    noter() {
      const a = this._data.appliances.find((x) => x.id === this._view.id);
      if (!a) return this.button("back", this.t("back"));
      return `<h3>${esc(this.t("noteFor", { a: a.name }))}</h3><textarea data-k="note" data-first rows="5" maxlength="500" aria-label="${esc(this.t("noteFor", { a: a.name }))}"></textarea><p class="dim">${this.t("noteHow")}</p>${this.button("savenote", this.t("save"), "go")}${a.note ? this.button("delnote", this.t("delNote")) : ""}${this.button("back", this.t("back"))}`;
    }
    /** Appliances that the meter cannot tell apart, as groups of two or more. */
    alike() {
      const all = this._data.appliances, groups = [];
      for (const a of all.filter((x) => x.similar)) {
        const pair = [a, all.find((x) => x !== a && x.name === a.similar)].filter(Boolean), old = groups.filter((g) => pair.some((x) => g.has(x)));
        const whole = new Set([...pair, ...old.flatMap((g) => [...g])]);
        for (const g of old) groups.splice(groups.indexOf(g), 1);
        if (whole.size > 1) groups.push(whole);
      }
      return groups.map((g) => [...g].sort((a, b) => a.name.localeCompare(b.name)));
    }
    /** A clear warning for each such group, with the appliances themselves as the example. */
    twins() {
      const sum = (x) => x.watts.reduce((a, b) => a + b, 0);
      const load = (x) => `${this.onPhases(x.watts)}${this.t("about", { a: `${this.fmt(sum(x) / 1000)} kW` })}`;
      return this.alike().map((g) => {
        const id = g[0].id, open = this._twins === id, plain = g.find((a) => !a.parts.length);
        const what = (a) => {
          const parts = a.parts.filter((x) => !x.entity);
          if (!parts.length) return load(a);
          const near = plain ? parts.reduce((x, y) => (Math.abs(sum(y) - sum(plain)) < Math.abs(sum(x) - sum(plain)) ? y : x)) : parts[0];
          return a.parts.length > 1 ? this.t("onePart", { a: load(near) }) : load(near);
        };
        const icon = (a) => `<ha-state-icon data-i="${esc(a.power || "")}" data-icon="${esc(a.icon || "")}"></ha-state-icon>`;
        const more = open ? `${g.map((a) => `<div class="row"><span>${esc(a.name)}</span><span>${esc(what(a))}</span></div>`).join("")}<p>${this.t("twinsWhy")}</p><p>${this.t("twinsHow")}</p><p>${this.t("twinsMute")}</p>` : "";
        return `<div class="twins"><button data-h="twins:${id}" aria-expanded="${open}"><span class="pair">${g.slice(0, 3).map(icon).join("")}</span><b>${esc(this.t("twins", { a: this.names(g.map((a) => a.name)) }))}</b><ha-icon icon="mdi:chevron-${open ? "up" : "down"}"></ha-icon></button>${more}</div>`;
      }).join("");
    }
    /** How big an unknown load must be to be suggested, and for the admin the way to change it. */
    limit(admin) {
      return `<div class="limit"><span>${this.t("limitNow", { a: this.fmt(this._data.smallest, 0) })}</span>${admin ? `<button class="gear" data-h="settings" aria-label="${this.t("limitSet")}" title="${this.t("limitSet")}"><ha-icon icon="mdi:cog-outline"></ha-icon></button>` : ""}</div>`;
    }
    /** What the user has left in the background, and the way back. */
    muted(admin) {
      const list = this._data.background;
      if (!list.length) return "";
      const row = (x) => `<div class="back"><span>${esc(x.name || this.t("unknownIs", { a: this.watt(x.watts.reduce((a, b) => a + b, 0)) }))}<br><span class="dim">${x.parts > 1 ? this.t("partsN", { n: x.parts }) : x.parts && !x.watts.some(Boolean) ? "" : `${this.onPhases(x.watts)}${this.t("about", { a: `${this.fmt(x.watts.reduce((a, b) => a + b, 0) / 1000)} kW` })}`}</span></span>${admin ? this.button(`unmute:${x.id}`, this.t("unmute")) : ""}</div>`;
      return `<div class="muted"><button data-h="muted" aria-expanded="${!!this._muted}"><span>${this.t("mutedN", { n: list.length })}</span><ha-icon icon="mdi:chevron-${this._muted ? "up" : "down"}"></ha-icon></button>${this._muted ? `<p class="dim">${this.t("mutedHow")}</p>${list.map(row).join("")}` : ""}</div>`;
    }
    /** When an appliance last stopped, in milliseconds. */
    ended(a) { return Math.max(0, ...a.runs.map(([start, length]) => (start + length) * 1000)); }
    /** Whether an appliance has a row of its own: it runs, pauses or has just stopped. */
    shows(a) { return !!a.since || a.paused || Date.now() - this.ended(a) < RECENT; }
    sub(a) {
      const many = a.parts.length, now = a.estimated ? this.t("about", { a: this.watt(a.now) }) : this.watt(a.now);
      if (many > 1) return `${this.t("partsN", { n: many })}${a.now >= 1 ? `, ${now}` : ""}`;
      // An appliance with a meter of its own is one part, but that tells nothing to the user
      if (many && a.parts[0].entity) return a.parts[0].now === null ? this.t("unknown") : a.parts[0].rated && !a.since ? this.t("ratedOn", { a: this.watt(a.parts[0].rated) }) : now;
      return `${this.onPhases(a.watts)}${this.t("about", { a: `${this.fmt(a.watts.reduce((x, y) => x + y, 0) / 1000)} kW` })}`;
    }
    more(a, admin) {
      const many = a.parts.length, sure = this._view?.cmd === "sure" && this._view.id === a.id;
      const edit = admin ? `${a.swap ? this.button(`swap:${a.id}`, this.t("swapTo", { a: a.similar })) : ""}${many === 1 && a.parts[0].rated ? this.button(`rate:${a.parts[0].id}`, this.t("rate")) : ""}${this.button(`add:${a.id}`, this.t("addPart"))}${a.since && (!many || a.parts.some((p) => !p.entity)) ? this.button(`wrong:${a.id}`, this.t("wasNot")) : ""}${this.button(`rename:${a.id}`, this.t("rename"))}${this.button(`note:${a.id}`, this.t(a.note ? "editNote" : "addNote"))}${this.button(`icons:${a.id}`, this.t("changeIcon"))}${this.button(`mute:${a.id}`, this.t("mute"))}${this.button(`${sure ? "forget" : "sure"}:${a.id}`, this.t(sure ? "forgetSure" : "forget"))}` : "";
      return `${a.note ? `<p class="note">${esc(a.note)}</p>` : ""}${many ? this.partList(a, admin) : ""}${a.similar ? `<p style="margin:0 0 4px" class="dim">${esc(this.t("mixes", { a: a.similar }))}</p>` : ""}<div class="duo">${a.power ? `<ha-button appearance="filled" variant="brand" data-e="${esc(a.power)}">${this.t("details")}</ha-button>` : ""}${edit}</div>`;
    }
    /** The resting appliances as icons with names. The opened one tells more under its own line of icons. */
    idle(list, admin) {
      const icon = (a) => {
        const open = this._open === a.id, end = this.ended(a), p = this.local(end), day = end >= this.midnight(0) ? this.t("today") : end >= this.midnight(-1) ? this.t("yesterday") : this.dateText(end);
        const last = end ? `. ${this.t("lastRun", { d: day.toLowerCase(), t: this.timeText(p.hour, p.minute) })}` : "";
        const panel = open ? `<div class="panel"><b>${esc(a.name)}</b><p class="dim">${this.sub(a)}${last}</p>${this.more(a, admin)}</div>` : "";
        return `<button data-h="open:${a.id}" aria-expanded="${open}" title="${esc(a.name)}" aria-label="${esc(`${a.name}, ${this.t("resting")}`)}"><ha-state-icon data-i="${esc(a.power || "")}" data-icon="${esc(a.icon || "")}"></ha-state-icon><span>${esc(hyphenate(a.name))}</span></button>${panel}`;
      };
      const plus = admin ? `<button class="plus" data-h="plus"><ha-icon icon="mdi:plus"></ha-icon><span>${this.t("plus")}</span></button>` : "";
      return `<div class="rest">${list.length ? `<h4>${this.t("resting")} <span>${list.length}</span></h4>` : ""}<div class="idle">${list.map(icon).join("")}${plus}</div></div>`;
    }
    /** What the run that goes on, or the latest one, has used, and the whole day since midnight. */
    energy(a) {
      return `${a.used == null ? "" : `, ${this.kwh(a.used)}`}${a.today == null ? "" : `, ${this.kwh(a.today)}\u00a0${this.t("usedToday")}`}`;
    }
    item(a, admin) {
      const open = this._open === a.id, on = a.since || a.paused, state = a.paused ? this.t("pausing") : a.since ? this.t("running") : this.t("stopped", { a: this.span((Date.now() - this.ended(a)) / 1000) });
      const long = a.since && !a.paused ? `, ${this.span(Date.now() / 1000 - a.since)}` : "";
      return `<button class="item ${on ? "on" : ""} ${a.paused ? "waits" : ""}" data-h="open:${a.id}" aria-expanded="${open}"><ha-state-icon data-i="${esc(a.power || "")}" data-icon="${esc(a.icon || "")}"></ha-state-icon><span>${esc(a.name)}<br><span class="dim">${this.sub(a)}${long}${this.energy(a)}</span>${a.similar && a.since && !a.parts.length ? `<br><span class="maybe">${esc(this.t("maybe", { a: a.similar }))}</span>` : ""}</span><span class="${on ? "" : "off"}">${state}</span></button>${open ? `<div class="more">${this.more(a, admin)}</div>` : ""}`;
    }
    body() {
      const d = this._data, admin = !!this._hass.user?.is_admin;
      if (d === undefined) return this.waiting(undefined);
      if (d === null) return `<p class="dim">${this.t("noLearn")}</p>`;
      const failed = this._error ? `<p class="bad" role="alert">${this.t("actFailed")}</p>` : "";
      if (admin && d.lesson) return (d.lesson.parts ? this.round(d.lesson) : this.lesson(d.lesson)) + failed;
      if (admin && this._view && this._view.cmd !== "sure") return ({ entities: () => this.picker(), add: () => this.ways(), move: () => this.mover(), plus: () => this.adder(), one: () => this.single(), oneof: () => this.singleName(), icons: () => this.icons(), note: () => this.noter(), rate: () => this.rater() }[this._view.cmd] || (() => this.chooser()))() + failed;
      const tabs = `<div class="tabs">${[["now", "nowTab"], ["past", "pastTab"]].map(([k, name]) => `<button data-h="tab:${k}" aria-pressed="${k === (this._tab || "now")}">${this.t(name)}</button>`).join("")}</div>`;
      if (this._tab === "past") return tabs + this.past() + failed;
      // One thing at a time: what is on now goes first, unless it has run often enough to be asked about
      const now = d.unknown.find((u) => u.id === d.strangers[0]), asked = d.questions.find((q) => q.id === now?.id);
      const ask = !admin ? "" : now && !asked ? this.stranger(now) : d.meter ? this.ownMeter(d.meter) : d.questions.length ? this.question(d.questions[0]) : "";
      const known = d.appliances.length, rank = (a) => (a.since && !a.paused ? 0 : a.since || a.paused ? 1 : 2);
      const sorted = [...d.appliances].sort((a, b) => rank(a) - rank(b) || a.name.localeCompare(b.name)), rows = sorted.filter((a) => this.shows(a));
      this._listed = new Set(rows.map((a) => a.id));
      const list = known ? `${rows.length ? `<div>${rows.map((a) => this.item(a, admin)).join("")}</div>` : `<p>${this.t("noneOn")}</p>`}${this.idle(sorted.filter((a) => !this._listed.has(a.id)).sort((a, b) => a.name.localeCompare(b.name)), admin)}${this.twins()}` : ask ? "" : `<h3>${this.t("nothing")}</h3><p>${this.t("nothingHow")}</p>`;
      const buttons = known ? "" : `<div style="margin-top:8px">${this.button("new", this.t("teach"), ask ? "" : "go")}${this.button("group", this.t("group"))}${this.button("one", this.t("byEntity"))}</div>`;
      return `${tabs}${ask}${list}${this.muted(admin)}${admin ? buttons : `<p class="dim">${this.t("adminOnly")}</p>`}${failed}${this.limit(admin)}${known ? `<p class="dim" style="margin-top:0">${this.t("estimate")}</p>` : ""}`;
    }
    paint() {
      this._drafts ??= {};
      const active = this.shadowRoot.activeElement, key = active?.dataset?.k, at = key && active.type !== "number" ? active.selectionStart : null;
      const toggled = active?.dataset?.h?.startsWith("toggle:") ? active.dataset.h : null, top = this.shadowRoot.querySelector(".scroll")?.scrollTop;
      if (this._shown === this._view) for (const input of this.shadowRoot.querySelectorAll("input, textarea")) this._drafts[input.dataset.k] = input.value;
      this._shown = this._view;
      super.paint();
      this.follow();
      for (const input of this.shadowRoot.querySelectorAll("input, textarea")) input.value = this._drafts[input.dataset.k] ?? "";
      this.filter();
      const list = this.shadowRoot.querySelector(".scroll");
      if (list && top) list.scrollTop = top;
      const again = key ? this.shadowRoot.querySelector(`[data-k="${key}"]`) : toggled && [...this.shadowRoot.querySelectorAll("[data-h]")].find((b) => b.dataset.h === toggled);
      if (again) this.focusOn(again, () => { if (at !== null) again.setSelectionRange?.(at, at); if (list && top) list.scrollTop = top; });
    }
    filter() {
      const text = this.shadowRoot.querySelector('[data-k="find"]')?.value.trim().toLowerCase() || "";
      for (const row of this.shadowRoot.querySelectorAll("[data-n]")) row.hidden = !row.dataset.n.includes(text);
    }
    /** What fills the card instead of the list: a step of teaching or a choice. */
    step() {
      const l = this._data?.lesson, v = this._view;
      if (l) return `lesson ${!!l.expired} ${!!l.watts} ${l.parts?.length} ${l.parts?.findLastIndex((p) => p.on)} ${!!l.familiar}`;
      return v && v.cmd !== "sure" ? v.cmd : "";
    }
    /** A step is much shorter than the list, so on a phone its text would be left above the screen. */
    follow() {
      const was = this._step, now = (this._step = this._hass.user?.is_admin ? this.step() : "");
      if (was === undefined || was === now || !(now || this._mine)) return;
      // Someone else may be teaching on another device: this page then stays where it is
      if (now.startsWith("lesson") && !this._mine) return;
      if (!now) this._mine = false;
      const show = () => {
        const box = this.getBoundingClientRect();
        if (box.height && box.top < (parseFloat(getComputedStyle(this).scrollMarginTop) || 0) - 1) this.scrollIntoView({ block: "start", behavior: "instant" });
      };
      show();
      // Once more when the card has its new height
      setTimeout(show, 250);
    }
    /** A new ha-card shows its content only after its own first update. */
    async focusOn(el, then) {
      await this.shadowRoot.querySelector("ha-card")?.updateComplete;
      el?.focus({ preventScroll: true });
      then?.();
    }
    after() {
      this.shadowRoot.querySelector("form")?.addEventListener("submit", (ev) => {
        ev.preventDefault();
        if (this._view?.cmd === "rate") this.rated();
        else if (this._view?.cmd === "oneof") this.addOne();
        else if (this._view?.cmd !== "entities" && this._view?.cmd !== "one") this.named(this.shadowRoot.querySelector("input").value);
      });
      this.shadowRoot.querySelector('[data-k="find"]')?.addEventListener("input", () => this.filter());
    }
  }

  /** Phases now, one day and the swings of a week, in kilowatts or amperes. Shows one thing at a time. */
  class Swing extends Base {
    static key = "swing";
    static ownTitle = true;
    static schema() { return [{ name: "unit", selector: { select: { mode: "dropdown", options: [{ value: "kW", label: "kW" }, { value: "A", label: "A" }] } } }]; }
    connectedCallback() {
      this._ro ??= new ResizeObserver(([r]) => {
        const w = Math.round(r.contentRect.width);
        if (w && w !== this._w) { this._w = w; if (this._config && this._hass) this.paint(); }
      });
      this.measure();
    }
    /** The element itself is inline and has no width. */
    measure() { const card = this.shadowRoot.querySelector("ha-card"); if (card) this._ro?.observe(card); }
    disconnectedCallback() { this._ro?.disconnect(); }
    setConfig(config) { this._unit = null; super.setConfig(config); }
    /** Amperes need the current of each phase. */
    amps() { return !!this.e.current_l1 && (this._unit || this._config.unit) === "A"; }
    act(what) {
      const [cmd, arg] = what.split(":");
      if (cmd === "unit") this._unit = arg;
      else if (cmd === "phase") this._phase = arg === "" || Number(arg) === this._phase ? null : Number(arg);
      else if (cmd === "day" || cmd === "show") this._day = Number(arg);
      this._at = null;
      this.paint();
      this.shadowRoot.querySelector(`[data-h="${what}"]`)?.focus({ preventScroll: true });
    }
    /** Rows of the chosen phase or of the whole home as { t, min, mean, max } in the shown unit. */
    series(data) {
      const amps = this.amps(), k = amps ? 1 : 1000, p = this._phase ?? null;
      const rows = (id) => (data?.[id] || []).filter((r) => r.mean !== null && r.min !== null && r.max !== null).map((r) => {
        const [lo, mid, hi] = [r.min / k, r.mean / k, r.max / k];
        // The direction of a current does not matter to the fuse
        return amps && lo < 0 ? { t: r.start, min: hi > 0 ? 0 : -hi, mean: Math.abs(mid), max: Math.max(-lo, hi) } : { t: r.start, min: lo, mean: mid, max: hi };
      });
      if (p !== null) return rows(this.e[`${amps ? "current" : "power"}_l${p + 1}`]);
      if (!amps) return rows(this.e.power_import);
      const all = new Map();
      for (const n of [1, 2, 3]) for (const r of rows(this.e[`current_l${n}`])) {
        const o = all.get(r.t);
        all.set(r.t, o ? { t: r.t, min: Math.max(o.min, r.min), mean: Math.max(o.mean, r.mean), max: Math.max(o.max, r.max) } : r);
      }
      return [...all.values()].sort((a, b) => a.t - b.t);
    }
    /** Statistics whose period moves on: the old ones stay on show while the new ones load. */
    moving(name, start, end, period, ids) {
      const data = this.stats(name, start, end, period, ids, ["min", "mean", "max"]), key = `${name}${ids}${end ?? ""}`;
      this._old ??= {};
      if (data) this._old[name] = { key, data };
      return data || (this._old[name]?.key === key ? this._old[name].data : data);
    }
    scale(rows, limit) {
      const high = Math.max(limit ? limit * 1.08 : 0, ...rows.map((r) => r.max), this.amps() ? 2 : 0.5), low = Math.min(0, ...rows.map((r) => r.min)), raw = (high - low) / 4;
      const tens = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 5, 10].map((x) => x * tens).find((x) => x >= raw);
      return { step, high: Math.ceil(high / step - 1e-9) * step, low: low < -0.02 * high ? Math.floor(low / step) * step : 0 };
    }
    frame(W, H, top, bottom, { step, high, low }, limit) {
      const y = (v) => H - bottom - ((v - low) / (high - low)) * (H - bottom - top), left = 28;
      let g = "";
      for (let v = low; v <= high + step / 2; v += step) g += `<path d="M${left} ${y(v)}H${W}" style="stroke:var(--divider-color)"/><text x="${left - 6}" y="${y(v) + 4}" text-anchor="end">${this.fmt(Math.abs(v) < 1e-9 ? 0 : v, step < 1 ? 1 : 0)}</text>`;
      if (limit) g += `<path d="M${left} ${y(limit)}H${W}" style="stroke:var(--secondary-text-color);stroke-width:1.5;stroke-dasharray:6 4"/><text x="${left + 4}" y="${y(limit) - 5}">${this.t("mainFuse", { a: this.fmt(limit, 0) })}</text>`;
      return { y, left, g };
    }
    value(v) { return `${this.fmt(v)} ${this.amps() ? "A" : "kW"}`; }
    clock(ms) { const p = this.local(ms); return this.timeText(p.hour, p.minute); }
    spark(rows, W, high, from) {
      const H = 34, x = (t) => ((t - from) / (Date.now() - from)) * (W - 6), y = (v) => H - 3 - (Math.max(0, v) / high) * (H - 8);
      if (rows.length < 2) return `<svg viewBox="0 0 ${W} ${H}" aria-hidden="true"></svg>`;
      const line = rows.map((r, i) => `${i ? "L" : "M"}${x(r.t).toFixed(1)} ${y(r.mean).toFixed(1)}`).join(""), last = rows[rows.length - 1];
      return `<svg viewBox="0 0 ${W} ${H}" aria-hidden="true"><path d="${line}L${x(last.t).toFixed(1)} ${H}L${x(rows[0].t).toFixed(1)} ${H}Z" style="fill:var(--buy);opacity:.12"/><path d="${line}" fill="none" style="stroke:var(--buy);stroke-width:2;stroke-linejoin:round"/><circle cx="${x(last.t).toFixed(1)}" cy="${y(last.mean).toFixed(1)}" r="4" style="fill:var(--buy)"/></svg>`;
    }
    dayPlot(rows, from, to, W, limit) {
      const H = 154, scale = this.scale(rows, limit), { y, left, g } = this.frame(W, H, 10, 20, scale, limit), x = (t) => left + ((t - from) / (to - from)) * (W - left - 2);
      this._plot = { rows, x, y, from, to, W, left };
      const twelve = this._hass.locale?.time_format === "12", hour = (h) => (twelve ? `${h % 12 || 12} ${h % 24 < 12 ? "AM" : "PM"}` : h);
      let out = g + [0, 6, 12, 18, 24].map((h) => `<text x="${h === 24 ? W : left + (h / 24) * (W - left - 2)}" y="${H - 3}" text-anchor="${h === 0 ? "start" : h === 24 ? "end" : "middle"}">${hour(h)}</text>`).join("");
      // A break in the readings is a break in the line
      const runs = [];
      for (const r of rows) { const run = runs[runs.length - 1]; if (run && r.t - run[run.length - 1].t <= 900000) run.push(r); else runs.push([r]); }
      for (const run of runs) {
        const p = (r, k) => `${x(r.t + 150000).toFixed(1)} ${y(r[k]).toFixed(1)}`;
        out += `<path d="M${run.map((r) => p(r, "max")).join("L")}L${[...run].reverse().map((r) => p(r, "min")).join("L")}Z" style="fill:var(--buy);opacity:.3"/><path d="M${run.map((r) => p(r, "mean")).join("L")}" fill="none" style="stroke:var(--buy);stroke-width:2;stroke-linejoin:round;stroke-linecap:round"/>`;
      }
      let text = this.t("noDay");
      if (rows.length) {
        const top = rows.reduce((a, r) => (r.max > a.max ? r : a)), tx = x(top.t + 150000), ty = y(top.max), before = tx > W * 0.6, near = limit && Math.abs(ty - y(limit)) < 12;
        text = this.t("peakAt", { a: this.value(top.max), b: this.clock(top.t) });
        out += `<circle cx="${tx}" cy="${ty}" r="4" style="fill:var(--primary-text-color)"/><text class="s" x="${tx + (before ? -9 : 9)}" y="${ty + (near ? 19 : 4)}" text-anchor="${before ? "end" : "start"}">${esc(text)}</text>`;
      } else out += `<text x="${(W + left) / 2}" y="${H / 2}" text-anchor="middle">${esc(this._loading ? this.t("loading") : text)}</text>`;
      return `<div class="plot"><svg class="day" viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${esc(text)}">${out}<path class="hair" style="stroke:var(--primary-text-color)"/></svg></div>`;
    }
    weekPlot(rows, days, W, limit) {
      const H = 174, scale = this.scale(rows, limit), { y, left, g } = this.frame(W, H, 20, 22, scale, limit), step = (W - left) / 7, chosen = this._day || 0;
      const lang = this._hass.locale?.language, name = (ms, weekday) => new Intl.DateTimeFormat(lang, { weekday, timeZone: this.zone() }).format(ms);
      let out = g, over = "";
      days.slice(0, 7).forEach((from, i) => {
        const own = rows.filter((r) => r.t >= from && r.t < days[i + 1]), x = left + step * (i + 0.5), offset = i - 6, on = offset === chosen;
        if (on) out += `<rect x="${x - step / 2 + 1}" y="0" width="${step - 2}" height="${H}" rx="8" style="fill:var(--soft)"/>`;
        let label = `${name(from, "long")}: ${this.t("noDayShort")}`;
        if (own.length) {
          const mid = own.map((r) => r.mean).sort((a, b) => a - b), at = (q) => mid[Math.round(q * (mid.length - 1))], low = Math.min(...own.map((r) => r.min)), high = Math.max(...own.map((r) => r.max)), mean = mid.reduce((a, b) => a + b) / mid.length;
          const box = Math.max(5, y(at(0.1)) - y(at(0.9)));
          out += `<rect x="${x - 4}" y="${y(high)}" width="8" height="${Math.max(2, y(low) - y(high))}" rx="4" style="fill:var(--buy);opacity:.3"/><rect x="${x - 8}" y="${y(at(0.9))}" width="16" height="${box}" rx="4" style="fill:var(--buy)"/><path d="M${x - 11} ${y(mean)}h22" style="stroke:var(--ha-card-background,var(--card-background-color,#fff));stroke-width:5"/><path d="M${x - 11} ${y(mean)}h22" style="stroke:var(--primary-text-color);stroke-width:2"/><text class="s ${on ? "bare" : ""}" x="${x}" y="${y(high) - 5}" text-anchor="middle">${this.fmt(high)}</text>`;
          label = this.t("rangeOf", { a: name(from, "long"), b: this.value(low), c: this.value(high), d: this.value(mean) });
        }
        out += `<text class="bare ${on ? "s" : ""}" x="${x}" y="${H - 6}" text-anchor="middle">${esc(name(from, "short"))}</text>`;
        over += `<button data-h="day:${offset}" aria-pressed="${on}" aria-label="${esc(label)}" title="${esc(label)}"></button>`;
      });
      return `<div class="plot"><svg viewBox="0 0 ${W} ${H}" height="${H}" aria-hidden="true">${out}</svg><div class="week">${over}</div></div>`;
    }
    body() {
      const title = this._config.title || this.t("swing"), amps = this.amps(), fuse = this.fuse(), unit = amps ? "A" : "kW", phases = !!this.e.power_l1;
      if (!phases) this._phase = null;
      const pair = this.e.current_l1 ? `<div class="tabs">${["kW", "A"].map((u) => `<button data-h="unit:${u}" aria-pressed="${u === unit}">${u}</button>`).join("")}</div>` : "";
      const head = `<div class="ttl"><h2>${esc(title)}</h2>${pair}</div>`;
      if (this.unavailable()) return `${head}<p>${this.t("noData")}</p>`;
      const p = this._phase ?? null, watts = this.three("power"), current = this.three("current").map((a) => (a === null ? null : Math.abs(a))), most = current.indexOf(Math.max(...current.map((a) => a ?? 0)));
      const digits = amps ? 1 : 2, now = amps ? current[p ?? most] : (p === null ? this.num(this.e.power_import) : watts[p]) / 1000;
      const whole = this.t(amps ? "busiest" : ["production_hidden", "without_production"].includes(this.basis()) || this.num(this.e.power_export) > 0 ? "buying" : "home"), who = p === null ? whole : PHASES[p];
      const id = this.e[p === null && !amps ? "power_import" : `${amps ? "current" : "power"}_l${(p ?? most) + 1}`];
      const top = `<div class="now"><button data-e="${esc(id)}"><b class="big">${now === null || Number.isNaN(now) ? "–" : this.fmt(now, digits)}<small>${unit}</small></b><span class="dim">${esc(this.t("isNow", { a: who }))}${amps && p === null ? `: ${PHASES[most]}` : ""}</span></button>${p === null ? "" : `<button class="home" data-h="phase:">${this.t("home")}</button>`}</div>`;
      const inner = Math.max(200, this._w || 366), wide = inner >= 640, W = wide ? Math.floor((inner - 32) / 2) : inner;
      const ids = amps ? [1, 2, 3].map((n) => this.e[`current_l${n}`]) : [this.e.power_import, ...(phases ? [1, 2, 3].map((n) => this.e[`power_l${n}`]) : [])];
      const day = this._day || 0, days = Array.from({ length: 8 }, (_, i) => this.midnight(i - 6)), from = days[day + 6], to = days[day + 7];
      let tiles = "";
      if (phases) {
        const start = Math.floor(Date.now() / 300000) * 300000 - 10800000, recent = this.moving("recent", start, null, "5minute", ids), k = amps ? 1 : 1000;
        const live = amps ? current : watts.map((w) => (w === null ? null : w / 1000));
        const lines = [1, 2, 3].map((n) => [...(recent?.[this.e[`${amps ? "current" : "power"}_l${n}`]] || []).filter((r) => r.mean !== null && r.start >= start).map((r) => ({ t: r.start, mean: amps ? Math.abs(r.mean) : r.mean / k })), ...(live[n - 1] === null ? [] : [{ t: Date.now(), mean: live[n - 1] }])]);
        const high = Math.max(amps ? 2 : 0.5, ...lines.flat().map((r) => r.mean)), side = inner < 218 ? inner - 20 : (inner - 16) / 3 - 20;
        tiles = `<div class="tiles">${PHASES.map((name, n) => {
          const a = current[n], state = fuse && a !== null ? (a > fuse ? "over" : a >= NEAR * fuse ? "near" : "") : "", kw = watts[n] === null ? "–" : `${this.fmt(watts[n] / 1000, 2)} kW`, am = a === null ? "–" : `${this.fmt(a)} A`;
          const small = amps ? kw : a === null ? "" : fuse ? `${this.fmt(a)} / ${this.fmt(fuse, 0)} A` : am;
          return `<button data-h="phase:${n}" aria-pressed="${p === n}" aria-label="${esc([name, kw, am, state && this.t(state === "over" ? "overWord" : "near")].filter(Boolean).join(", "))}"><span class="top"><b>${name}</b>${fuse && a !== null ? this.gauge(a, fuse, Math.max(30, Math.min(48, side - 26))) : ""}</span><span class="n">${live[n] === null ? "–" : this.fmt(live[n], digits)}<small>${unit}</small></span>${this.spark(lines[n], side, high, start)}<span class="dim">${small}</span>${state ? `<span class="dim">${this.t(state === "over" ? "overWord" : "near")}</span>` : ""}</button>`;
        }).join("")}</div>`;
      }
      const limit = amps ? fuse : null, one = this.moving("day", from, day ? to : null, "5minute", ids), all = this.moving("week", days[0], null, "hour", ids);
      this._loading = one === undefined;
      const dayRows = this.series(one).filter((r) => r.t >= from && r.t < to);
      // The hour that is going on has no hourly statistics yet
      const week = this.series(all), rest = day ? [] : dayRows.filter((r) => r.t >= (week.length ? week[week.length - 1].t + 3600000 : from));
      if (rest.length) week.push({ t: rest[0].t, min: Math.min(...rest.map((r) => r.min)), max: Math.max(...rest.map((r) => r.max)), mean: rest.reduce((a, r) => a + r.mean, 0) / rest.length });
      const label = `${esc(who)}, ${unit}`, cap = (text) => text.charAt(0).toUpperCase() + text.slice(1);
      // An older day is chosen from the week, and has a place here only while it is on show
      const older = day < -1 ? [[day, `${cap(new Intl.DateTimeFormat(this._hass.locale?.language, { weekday: "short", timeZone: this.zone() }).format(from))} ${this.dateText(from)}`]] : [];
      const pick = `<div class="tabs">${[[0, this.t("today")], [-1, this.t("yesterday")], ...older].map(([d, name]) => `<button data-h="show:${d}" aria-pressed="${d === day}">${esc(name)}</button>`).join("")}</div>`;
      const swatch = (w, h, style = "") => `<i style="width:${w}px;height:${h}px;${style}"></i>`;
      return `${head}${top}${tiles}<div class="two"><div><div class="pick">${pick}<span class="read" data-label="${label}">${label}</span></div>${this.dayPlot(dayRows, from, to, W, limit)}<div class="key"><span>${swatch(16, 2)}${this.t("mean")}</span><span>${swatch(16, 10, "border-radius:3px;opacity:.3")}${this.t("span")}</span></div></div><div><h3>${this.t("week")}<span>${label}</span></h3>${this.weekPlot(week, days, W, limit)}<div class="key"><span>${swatch(12, 12, "border-radius:3px")}${this.t("usual")}</span><span>${swatch(7, 14, "border-radius:4px;opacity:.3")}${this.t("span")}</span><span>${swatch(16, 2, "background:var(--primary-text-color)")}${this.t("mean")}</span></div></div></div>`;
    }
    /** A finger or a mouse on the day reads the value of that moment. */
    after() {
      this.measure();
      const svg = this.shadowRoot.querySelector("svg.day"), read = this.shadowRoot.querySelector(".read");
      if (!svg) return;
      const show = () => {
        const { rows, x, W, left, from, to } = this._plot, hair = svg.querySelector(".hair");
        const t = this._at === null || this._at === undefined ? null : from + ((this._at * W - left) / (W - left - 2)) * (to - from) - 150000;
        const r = t === null || !rows.length ? null : rows.reduce((a, b) => (Math.abs(b.t - t) < Math.abs(a.t - t) ? b : a));
        const row = read.parentElement, tall = row.offsetHeight, short = r && `${this.clock(r.t)}: ${this.value(r.mean)}`;
        read.textContent = r ? `${short} (${this.fmt(r.min)}–${this.fmt(r.max)})` : read.dataset.label;
        // A second line would move the graph under the finger
        if (r && row.offsetHeight > tall) read.textContent = short;
        if (r) hair.setAttribute("d", `M${x(r.t + 150000)} 10V134`); else hair.removeAttribute("d");
      };
      const move = (ev) => { const box = svg.getBoundingClientRect(); this._at = (ev.clientX - box.left) / box.width; show(); };
      svg.addEventListener("pointerdown", move);
      svg.addEventListener("pointermove", move);
      svg.addEventListener("pointerleave", (ev) => {
        if (!svg.isConnected) return; // only painted again under the pointer
        const at = this._at;
        const clear = () => { if (this._at === at) { this._at = null; this.paint(); } };
        if (ev.pointerType === "mouse") clear(); else setTimeout(clear, 5000);
      });
      show();
    }
  }

  /** The use of whole days against the outdoor temperature. A house answers to the cold slowly, so hours would not tell. */
  class Weather extends Base {
    static LEAST = 10;
    static schema(t) {
      return [
        { name: "weatherFrom", help: "weatherFromHow", selector: { select: { mode: "dropdown", options: ["own", "fmi"].map((value) => ({ value, label: t(`w_${value}`) })) } } },
        { name: "temperature", help: "temperatureHow", visible: { field: "weatherFrom", operator: "not_eq", value: "fmi" }, selector: { entity: { filter: { domain: "sensor", device_class: "temperature" } } } },
        { name: "older", help: "olderHow", selector: { statistic: {} } },
        { name: "leave", help: "leaveHow", selector: { entity: { multiple: true, filter: { domain: "sensor", device_class: "energy" } } } },
        { name: "compare", help: "compareHow", default: 365, selector: { number: { min: 30, max: 730, step: 1, mode: "box" } } },
      ];
    }
    /** A sensor whose name tells that it is outdoors is a good first guess. */
    static getStubConfig(hass) {
      const found = Object.values(hass.states).find((s) => s.entity_id.startsWith("sensor.") && s.attributes.device_class === "temperature" && s.attributes.state_class && Number.isFinite(Number(s.state))
        && /ulko(na|l|i|$|[ _])|piha|outdoor|outside/i.test(`${s.entity_id} ${s.attributes.friendly_name}`) && !/maa|vesi|vede|soil|water|akku|batter/i.test(`${s.entity_id} ${s.attributes.friendly_name}`));
      return { ...super.getStubConfig(hass), ...(found ? { weatherFrom: "own", temperature: found.entity_id } : hass.config?.country === "FI" ? { weatherFrom: "fmi" } : {}) };
    }
    /** Whether the temperature comes from the nearest station of the Finnish Meteorological Institute. */
    fmi() { return this._config.weatherFrom === "fmi"; }
    connectedCallback() {
      this._ro ??= new ResizeObserver(([r]) => {
        const w = Math.round(r.contentRect.width);
        if (w && w !== this._w) { this._w = w; if (this._config && this._hass) this.paint(); }
      });
      this.measure();
    }
    measure() { const card = this.shadowRoot.querySelector("ha-card"); if (card) this._ro?.observe(card); }
    disconnectedCallback() { this._ro?.disconnect(); }
    /** Whole days are drawn, so readings do not matter. */
    watch() { return [this.e.price].filter(Boolean); }
    count(key, usual, low, high) { return Math.min(high, Math.max(low, Math.round(Number(this._config[key])) || usual)); }
    left() { return [].concat(this._config.leave || []).filter((id) => id !== this.e.energy_import); }
    /** Celsius in the unit of Home Assistant, as a temperature or as a difference. */
    c(value, difference = false) { return this.degrees() === "°F" ? value * 1.8 + (difference ? 0 : 32) : value; }
    deg(value) { return `${new Intl.NumberFormat(this.tag(), { maximumFractionDigits: 0, signDisplay: "exceptZero" }).format(Math.round(value) || 0)}°`; }
    kwh(value) { return this.fmt(value, value < 10 ? 1 : 0); }
    /** The whole days with both the use and the temperature, the oldest first. */
    days(data, temperatures) {
      const today = this.midnight(0), main = this.e.energy_import || this.e.power_import, older = this._config.older, all = new Map();
      const used = (r) => (Number.isFinite(r.change) ? r.change : Number.isFinite(r.mean) ? (r.mean * 24) / 1000 : 0);
      // The first day of a meter is seldom whole
      const put = (id) => { for (const r of (data[id] || []).slice(1)) if (used(r) > 0) all.set(r.start, used(r)); };
      if (older) put(older);
      put(main);
      const off = new Map();
      this._out = this.left().map((id) => ({ id, days: new Map((data[id] || []).map((r) => [r.start, Math.max(0, r.change || 0)])) }));
      for (const { days } of this._out) for (const [at, kwh] of days) off.set(at, (off.get(at) || 0) + kwh);
      const prices = new Map((data[this.e.price] || []).map((r) => [r.start, r.mean]));
      return temperatures.filter((r) => r.start < today && Number.isFinite(r.mean) && all.has(r.start)).map((r) => {
        const whole = all.get(r.start);
        return { at: r.start, t: r.mean, whole, kwh: Math.max(0, whole - (off.get(r.start) || 0)), price: prices.get(r.start) ?? null };
      }).sort((a, b) => a.at - b.at);
    }
    /** The usual use: level on warm days, and below the heating limit so much more for each colder degree.
     * Days that stand out, such as a day with guests, weigh less than the others. */
    model(days) {
      const list = days.filter((d) => d.t <= this.c(20)), sorted = list.map((d) => d.t).sort((a, b) => a - b), at = (q) => sorted[Math.round(q * (sorted.length - 1))];
      if (list.length < Weather.LEAST || at(0.95) - at(0.05) < this.c(5, true)) return { wait: true };
      const median = (values) => { const v = [...values].sort((a, b) => a - b), m = v.length >> 1; return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2; };
      const fit = (limit) => {
        const x = list.map((d) => Math.max(0, limit - d.t));
        let w = list.map(() => 1), base = 0, slope = 0, miss = [];
        for (let i = 0; i < 12; i++) {
          let n = 0, sx = 0, sy = 0, xx = 0, xy = 0;
          list.forEach((d, j) => { n += w[j]; sx += w[j] * x[j]; sy += w[j] * d.kwh; xx += w[j] * x[j] * x[j]; xy += w[j] * x[j] * d.kwh; });
          const spread = n * xx - sx * sx;
          slope = spread > 1e-9 ? (n * xy - sx * sy) / spread : 0;
          base = (sy - slope * sx) / n;
          if (base < 0) { base = 0; slope = xy / xx; }
          miss = list.map((d, j) => d.kwh - base - slope * x[j]);
          const usual = Math.max(0.1, 1.48 * median(miss.map(Math.abs)));
          w = miss.map((m) => Math.min(1, (1.3 * usual) / Math.max(1e-9, Math.abs(m))));
        }
        return { limit, base, slope, error: miss.reduce((a, m) => a + Math.abs(m), 0), band: 2.2 * median(miss.map(Math.abs)) };
      };
      // The limit is seen only when there are clearly warmer days too. A few mild ones would give a false limit
      const limits = Array.from({ length: 21 }, (_, i) => this.c(8 + i / 2)).filter((l) => list.filter((d) => d.t > l + this.c(3, true)).length >= 5 && list.filter((d) => d.t < l).length >= 5);
      const best = limits.length ? limits.map(fit).reduce((a, b) => (b.error < a.error ? b : a)) : { ...fit(this.c(12)), guess: true };
      const mid = median(list.map((d) => d.kwh)), plain = list.reduce((a, d) => a + Math.abs(d.kwh - mid), 0);
      return best.slope <= 0 || best.error > 0.92 * plain ? { flat: true } : best;
    }
    usual(m, t) { return m.base + m.slope * Math.max(0, m.limit - t); }
    /** What went to the cold on a day, at most all of it. */
    cold(m, d) { return Math.min(d.kwh, m.slope * Math.max(0, m.limit - d.t)); }
    notes(m) {
      const sold = this._hass.states[this.e.energy_export];
      return [this._station ? this.t("fmiFrom", { a: esc(this._station.station), b: this.fmt(this._station.distance, this._station.distance < 10 ? 1 : 0) }) : "", m.limit === undefined ? "" : this.t(m.guess ? "coldGuess" : "coldLimit", { a: this.deg(m.limit) }), sold && Number(sold.state) > 0 ? this.t("coldBought") : ""].filter(Boolean).join(" ");
    }
    act(what) { if (what === "out") { this._outOpen = !this._outOpen; this.paint(); } }
    /** The appliances left out and what they used on the days of the card. A tap lists them. */
    out(days) {
      const list = this._out.map(({ id, days: own }) => {
        const found = days.filter((d) => own.has(d.at));
        return { id, kwh: found.length ? found.reduce((a, d) => a + own.get(d.at), 0) : null };
      }).sort((a, b) => (b.kwh ?? -1) - (a.kwh ?? -1));
      if (!list.length) return "";
      const open = !!this._outOpen, one = list.length === 1, known = list.filter((x) => x.kwh !== null), text = (kwh, ids) => (ids.some((id) => this.guessed(id)) ? this.t("about", { a: `${this.kwh(kwh)} kWh` }) : `${this.kwh(kwh)} kWh`), icon = (id) => `<ha-state-icon data-i="${esc(id)}"></ha-state-icon>`;
      const rows = () => list.map((x) => `<button class="out" data-e="${esc(x.id)}">${icon(x.id)}<span>${esc(this.nameOf(x.id))}</span><span class="dim">${x.kwh === null ? "–" : text(x.kwh, [x.id])}</span></button>`).join("");
      return `<div class="changes"><button data-h="out" aria-expanded="${open}">${one ? icon(list[0].id) : `<ha-icon icon="mdi:minus-circle-outline"></ha-icon>`}<span><b>${one ? this.t("leftOne", { a: esc(this.nameOf(list[0].id)) }) : this.t("leftN", { n: list.length })}</b>${known.length ? ` <span class="dim">${text(known.reduce((a, x) => a + x.kwh, 0), known.map((x) => x.id))}</span>` : ""}</span><ha-icon icon="mdi:chevron-${open ? "up" : "down"}"></ha-icon></button>${open ? `<div>${rows()}<p class="dim">${this.t("leftWhy", { n: days.length })}</p></div>` : ""}</div>`;
    }
    grid(W, left, y, values, text) { return values.map((v) => `<path d="M${left} ${y(v)}H${W}" style="stroke:var(--divider-color)"/><text x="${left - 6}" y="${y(v) + 4}" text-anchor="end">${text(v)}</text>`).join(""); }
    /** Even steps from zero up over the highest value. */
    steps(high, parts = 4) {
      const raw = high / parts, tens = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 5, 10].map((x) => x * tens).find((x) => x >= raw - 1e-9), n = Math.ceil(high / step - 1e-9);
      return Array.from({ length: n + 1 }, (_, i) => i * step);
    }
    body() {
      const fmi = this.fmi(), id = fmi ? null : this._config.temperature, count = this.count("compare", 365, 30, 730);
      if (!id && !fmi) return `<p>${this.t("coldPick")}</p>`;
      const ids = [id, this.e.energy_import || this.e.power_import, this._config.older, this.e.price, this.e.transfer_price, ...this.left()].filter(Boolean);
      const data = this.stats("weather", this.midnight(-count), null, "day", [...new Set(ids)], ["change", "mean"]);
      const found = fmi ? this.ask("fmi", count, { type: "sahkotaulu/fmi", days: count }) : null;
      if (!data) return this.waiting(data);
      if (fmi && !found) return found === null ? `<p class="dim">${this.t("fmiFailed")}</p>` : this.waiting(found);
      if (fmi && !found.near) return `<p>${this.t("fmiFar")}</p>`;
      this._station = found;
      const days = this.days(data, fmi ? found.days.map(([start, t]) => ({ start, mean: this.c(t) })) : data[id] || []);
      const early = days.length < Weather.LEAST && !this._config.older ? ` ${this.t("coldOlder")}` : "";
      if (!days.length) return `<p class="dim">${this.t("coldNone")}${early}</p>`;
      const month = Object.fromEntries([this.e.price, this.e.transfer_price].filter(Boolean).map((p) => [p, (data[p] || []).slice(-30)]));
      const m = this.model(days), price = this.average(month);
      const hint = m.wait ? this.t("coldWait", { a: Weather.LEAST, b: this.fmt(this.c(5, true), 0), c: days.length }) + early : m.flat ? this.t("coldFlat") : "";
      return this.draw(days, m, price, hint, Math.max(180, this._w || 366));
    }
    /** A finger or a mouse on the picture reads the nearest day. */
    after() {
      this.measure();
      const plot = this.shadowRoot.querySelector(".plot"), read = plot?.querySelector(".read");
      if (!plot || !this._points) return;
      const show = () => {
        const p = this._points.find((x) => x.d.at === this._at);
        read.textContent = p ? `${this.dateText(p.d.at + 43200000)}: ${this.deg(p.d.t)}, ${this.kwh(p.d.kwh)} kWh` : "";
        for (const ring of plot.querySelectorAll(".ring")) {
          const at = p?.[ring.dataset.at];
          ring.toggleAttribute("hidden", !at);
          if (at) { ring.setAttribute("cx", at[0]); ring.setAttribute("cy", at[1]); }
        }
      };
      for (const svg of plot.querySelectorAll("svg")) {
        const move = (ev) => {
          const box = svg.getBoundingClientRect(), x = ev.clientX - box.left, y = ev.clientY - box.top;
          const far = (p) => (this.constructor.flat ? Math.abs(p.a[0] - x) : Math.hypot(p.a[0] - x, p.a[1] - y));
          this._at = this._points.reduce((a, b) => (far(b) < far(a) ? b : a)).d.at;
          show();
        };
        svg.addEventListener("pointerdown", move);
        svg.addEventListener("pointermove", move);
        svg.addEventListener("pointerleave", (ev) => {
          if (!svg.isConnected) return; // only painted again under the pointer
          const at = this._at, clear = () => { if (this._at === at) { this._at = null; show(); } };
          if (ev.pointerType === "mouse") clear(); else setTimeout(clear, 5000);
        });
      }
      show();
    }
  }
  class Cold extends Weather {
    static key = "cold";
    static WINTER = 30;
    static YEAR = 350;
    /** The design outdoor temperatures of the four climate zones of Finland. */
    static DESIGN = { 1: -26, 2: -29, 3: -32, 4: -38 };
    /** Normal heating degree days S17 of 1991–2020 at the reference places of the Finnish Meteorological Institute
     * (name, latitude, longitude, degree days of a year). Source: Finnish Meteorological Institute, CC BY 4.0. */
    static PLACES = [["Maarianhamina", 60.1, 19.94, 3630], ["Vantaa", 60.32, 24.96, 3895], ["Helsinki", 60.18, 24.94, 3689], ["Pori", 61.47, 21.8, 3976], ["Turku", 60.45, 22.27, 3871], ["Pirkkala", 61.42, 23.6, 4233], ["Lahti", 60.98, 25.66, 4238], ["Lappeenranta", 61.06, 28.19, 4303], ["Jyväskylä", 62.4, 25.68, 4622], ["Vaasa", 63.1, 21.62, 4276], ["Kuopio", 62.89, 27.63, 4607], ["Joensuu", 62.6, 29.76, 4755], ["Kajaani", 64.23, 27.73, 5075], ["Oulu", 65.01, 25.47, 4834], ["Sodankylä", 67.42, 26.59, 5924], ["Ivalo", 68.66, 27.54, 5996]];
    /** What the user has told about the house in the settings of the integration. */
    home() { return this._hass.states[this.e.power_import]?.attributes || {}; }
    also() { const h = this.home(); return ["heating", "extra_heat", "floor_area", "water", "climate_zone", "renovation"].map((k) => h[k]).join(" "); }
    act(what) {
      if (what === "home") openSettings();
      else if (what === "how") { this._how = !this._how; this.paint(); }
      else super.act(what);
    }
    /** The days of the last year, or of two years when there is a renovation to compare with. */
    year() {
      const id = this.fmi() ? null : this._config.temperature, main = this.e.energy_import || this.e.power_import;
      const span = this.home().renovation ? 730 : 366;
      // A day more, because the first day of a meter is seldom whole
      const data = this.stats("year", this.midnight(-span - 1), null, "day", [...new Set([id, main, this._config.older, ...this.left()].filter(Boolean))], ["change", "mean"]);
      const found = this.fmi() ? this.ask("fmiYear", span, { type: "sahkotaulu/fmi", days: span }) : null;
      if (!data) return null;
      const temperatures = this.fmi() ? (found?.days || []).map(([start, t]) => ({ start, mean: this.c(t) })) : data[id] || [];
      const out = this._out, days = this.days(data, temperatures);
      this._out = out;
      return { data, days };
    }
    /** The use against the temperature from November to February, when the sun warms little and the heating is on.
     * Days that stand out weigh less than the others. */
    winter(days) {
      const list = days.filter((d) => [10, 11, 0, 1].includes(new Date(d.at + 43200000).getMonth()) && d.t < this.c(8)), n = list.length;
      const t = list.map((d) => d.t).sort((a, b) => a - b), at = (q) => t[Math.round(q * (n - 1))];
      if (n < Cold.WINTER || at(0.95) - at(0.05) < this.c(5, true)) return { n };
      const median = (values) => { const v = [...values].sort((a, b) => a - b), m = v.length >> 1; return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2; };
      let w = list.map(() => 1), base = 0, slope = 0, usual = 0, mean = 0, spread = 0, total = 0;
      for (let i = 0; i < 12; i++) {
        total = w.reduce((a, b) => a + b, 0);
        mean = list.reduce((a, d, j) => a + w[j] * d.t, 0) / total;
        const use = list.reduce((a, d, j) => a + w[j] * d.kwh, 0) / total;
        spread = list.reduce((a, d, j) => a + w[j] * (d.t - mean) ** 2, 0);
        slope = -list.reduce((a, d, j) => a + w[j] * (d.t - mean) * (d.kwh - use), 0) / spread;
        base = use + slope * mean;
        const miss = list.map((d) => d.kwh - base + slope * d.t);
        usual = Math.max(0.1, 1.48 * median(miss.map(Math.abs)));
        w = miss.map((m) => Math.min(1, (1.3 * usual) / Math.max(1e-9, Math.abs(m))));
      }
      if (!(slope > 0)) return { n };
      // range is the 95 % interval of the slope, error the deviation of the level at a temperature
      return { n, slope, mean, range: (1.96 * usual) / Math.sqrt(spread), at: (v) => base - slope * v, error: (v) => usual * Math.sqrt(1 / total + (v - mean) ** 2 / spread) };
    }
    static day(text) { const [y, m, d] = String(text).split("-").map(Number); return new Date(y, m - 1, d).getTime(); }
    /** The winters before and after a renovation, at the same temperature. */
    renovated(days, when) {
      const day = Cold.day(when), before = this.winter(days.filter((d) => d.at < day)), after = this.winter(days.filter((d) => d.at > day));
      if (!before.slope || !after.slope) return { before: before.n, after: after.n };
      const t = (before.mean * before.n + after.mean * after.n) / (before.n + after.n), a = before.at(t), diff = after.at(t) - a;
      const clear = Math.abs(diff) > 1.96 * Math.hypot(before.error(t), after.error(t));
      return { before: before.n, after: after.n, change: clear ? Math.round((diff / Math.max(0.1, a)) * 100) : 0 };
    }
    /** The electricity of the last year. Never from a part of a year, which would mislead. */
    bought(data) {
      const main = this.e.energy_import || this.e.power_import, from = this.midnight(-365), today = this.midnight(0), used = new Map();
      for (const id of [this._config.older, main].filter(Boolean))
        for (const r of (data[id] || []).slice(1)) {
          const kwh = Number.isFinite(r.change) ? r.change : Number.isFinite(r.mean) ? (r.mean * 24) / 1000 : 0;
          if (r.start >= from && r.start < today && kwh > 0) used.set(r.start, kwh);
        }
      const off = new Map();
      for (const id of this.left()) for (const r of data[id] || []) off.set(r.start, (off.get(r.start) || 0) + Math.max(0, r.change || 0));
      let sum = 0;
      for (const [at, kwh] of used) sum += Math.max(0, kwh - (off.get(at) || 0));
      // A few missing days are filled with the average of the others
      return { days: used.size, kwh: used.size >= Cold.YEAR ? (sum / used.size) * 365 : null };
    }
    /** The bought electricity of a square metre as in a normal year. Only the part that follows the cold is changed,
     * and the normal year is that of the reference place nearest to home. */
    normal(days, kwh) {
      const { country, latitude, longitude } = this._hass.config || {};
      if (country !== "FI" || !Number.isFinite(latitude) || days.length < Cold.YEAR) return null;
      const m = this.model(days);
      if (m.slope === undefined) return null;
      // Degree days under +17 °C. Warm days of spring and autumn are left out, as the institute does
      const actual = (days.reduce((a, d) => {
        const t = this.degrees() === "°F" ? (d.t - 32) / 1.8 : d.t, month = new Date(d.at + 43200000).getMonth();
        return a + (t < (month < 6 ? 10 : 12) ? 17 - t : 0);
      }, 0) * 365) / days.length;
      if (!(actual > 0)) return null;
      const far = ([, lat, lon]) => Math.hypot(lat - latitude, (lon - longitude) * Math.cos((latitude * Math.PI) / 180));
      const [place, , , usual] = Cold.PLACES.reduce((a, b) => (far(b) < far(a) ? b : a));
      const heating = Math.min(kwh, (days.reduce((a, d) => a + this.cold(m, d), 0) * 365) / days.length);
      return { place, usual, actual, kwh: kwh + heating * (usual / actual - 1), part: heating / kwh };
    }
    /** The numbers of the house and what explains them. With district heat, oil or wood the meter does not see the heating. */
    house() {
      const { heating, extra_heat, floor_area: size, water, climate_zone, renovation } = this.home(), none = { html: "", how: [], guide: "" };
      const electric = ["direct", "storage", "air_water", "ground_source"].includes(heating), pump = heating === "air_water" || heating === "ground_source";
      if (!heating || (!electric && !size)) return none;
      const year = this.year();
      if (!year) return none;
      const tiles = [], waits = [], how = [], tile = (label, value, sub) => `<div class="house"><span class="dim">${label}</span><b>${value}</b><span class="dim">${sub}</span></div>`;
      let compared = "", loss = null, area = null;
      if (electric) {
        const from = this.midnight(-365);
        let fit = this.winter(year.days.filter((d) => d.at >= from)), since = false;
        if (renovation) {
          const after = this.winter(year.days.filter((d) => d.at > Cold.day(renovation) && d.at >= from));
          if (after.slope) { fit = after; since = true; }
        }
        if (fit.slope) {
          // From kWh a day for one degree of the card to watts for one degree Celsius
          const watts = (v) => (v * this.c(1, true) * 1000) / 24, whole = !pump && (!extra_heat || extra_heat === "none");
          loss = watts(fit.slope);
          tiles.push(tile(this.t(whole ? "homeLoss" : "homeMore"), `${this.fmt(watts(fit.slope), 0)}<small>W</small>`, `±${this.fmt(watts(fit.range), 0)} ${this.t("perDegree")} (W/K)`));
          how.push(this.t("winterHow", { n: fit.n }), since ? this.t("sinceRenovation") : "");
          const coldest = Cold.DESIGN[climate_zone];
          if (coldest) {
            const kw = Math.max(0, fit.at(this.c(coldest))) / 24;
            tiles.push(tile(this.t("frost", { a: this.deg(this.c(coldest)) }), `${this.fmt(kw, kw < 10 ? 1 : 0)}<small>kW</small>`, this.t("frostSub")));
            how.push(this.t(pump ? "frostPump" : "frostHow"));
          } else how.push(this.t("frostZone"));
        } else waits.push(this.t("winterWait", { a: Cold.WINTER, b: fit.n }));
        if (renovation) {
          const r = this.renovated(year.days, renovation);
          if (r.change === undefined) waits.push(this.t("renoWait", { a: Cold.WINTER, b: r.before, c: r.after }));
          else {
            const [icon, colour] = !r.change ? ["mdi:approximately-equal", "var(--secondary-text-color)"] : r.change < 0 ? ["mdi:arrow-down", "var(--success-color,#43a047)"] : ["mdi:arrow-up", "var(--warn)"];
            compared = `<div class="verdict" style="--c:${colour}"><ha-icon icon="${icon}"></ha-icon><span><b>${this.t(!r.change ? "renoSame" : r.change < 0 ? "renoLess" : "renoMore", { a: Math.abs(r.change) })}</b><span class="dim">${this.t("renoSub", { b: r.before, c: r.after })}</span></span></div>`;
            how.push(this.t("renoHow"));
          }
        }
      }
      if (size) {
        const { days, kwh } = this.bought(year.data);
        if (kwh === null) waits.push(this.t("areaWait", { a: Cold.YEAR, b: days }));
        else {
          const from = this.midnight(-365), fixed = electric ? this.normal(year.days.filter((d) => d.at >= from), kwh) : null;
          area = kwh / size;
          tiles.push(tile(this.t("areaTitle"), `${this.fmt(kwh / size, 0)}<small>kWh/m²</small>`, !electric ? this.t("areaNoHeat") : fixed ? this.t("areaNormal", { a: this.fmt(fixed.kwh / size, 0) }) : ""));
          if (fixed) how.push(this.t("normalHow", { p: fixed.place, h: this.fmt(fixed.part * 100, 0), a: this.fmt(fixed.actual, 0), b: this.fmt(fixed.usual, 0) }));
          const inside = water === "electric" || (water === "heating" && electric);
          how.push(water ? this.t(inside ? "areaWater" : "areaNoWater") : "", this.left().length ? this.t("areaLeft") : "");
        }
      }
      return { html: `${tiles.length ? `<div class="facts">${tiles.join("")}</div>` : ""}${compared}${waits.map((w) => `<p class="dim">${w}</p>`).join("")}`, how, guide: this.guide(electric, pump, extra_heat, size, loss, area) };
    }
    /** What is usual for the heat loss of a square metre (W/K) and for the bought electricity with direct electric
     * heating (kWh/m²). Rough estimates for detached houses in Finland. */
    static LOSS = [0.8, 1.5];
    static AREA = [80, 150];
    /** What a small, a usual and a large number mean. The row of this house stands out when its number is known. */
    scale(title, key, [low, high], digits, mine) {
      const f = (v) => this.fmt(v, digits), own = mine === null ? null : Number(mine.toFixed(digits));
      const rows = [["Small", this.t("gUnder", { a: f(low) }), own < low], ["Usual", `${f(low)}–${f(high)}`, own >= low && own <= high], ["Large", this.t("gOver", { a: f(high) }), own > high]];
      return `<table><caption>${title}</caption><tbody>${rows.map(([k, range, on]) => `<tr${own !== null && on ? ' class="on"' : ""}><th scope="row">${this.t(`g${k}`)}<span>${range}</span>${own !== null && on ? `<span>${this.t("gYours", { a: f(own) })}</span>` : ""}</th><td>${this.t(`${key}${k}`)}</td></tr>`).join("")}</tbody></table>`;
    }
    /** What the numbers of the house mean. Shown from the first day, before there are enough days for the numbers. */
    guide(electric, pump, extra, size, loss, area) {
      const p = (text) => `<p>${text}</p>`, n = (v) => this.fmt(v, 0), out = [];
      let rough = false;
      if (electric) {
        const whole = !pump && (!extra || extra === "none"), example = { a: n(150), b: n(1500), c: n(36) };
        out.push(`<h4>${this.t(whole ? "gLoss" : "gMore")}</h4>`, p(this.t(whole ? "gLossWhat" : "gMoreWhat", example)));
        if (whole) {
          const limits = size ? Cold.LOSS.map((v) => Math.round((v * size) / 5) * 5) : Cold.LOSS;
          out.push(this.scale(size ? this.t("gHouse", { a: n(size) }) : this.t("gSquare"), "gLoss", limits, size ? 0 : 1, size ? loss : null), p(this.t("gLossMore")));
          rough = true;
        } else out.push(p(this.t(pump ? "homePump" : "homeExtra")), p(this.t("gMoreScale")));
      }
      out.push(`<h4>${this.t("gArea")}</h4>`, p(this.t(electric ? "gAreaWhat" : "gAreaNoHeat", { a: n(18000), b: n(150), c: n(120) })));
      if (electric) {
        rough = true;
        out.push(pump ? p(this.t("gAreaPump", { a: `${n(Cold.AREA[0])}–${n(Cold.AREA[1])}` })) : this.scale(this.t("gDirect"), "gArea", Cold.AREA, 0, area), p(this.t("gAreaMore")));
      }
      if (!size) out.push(p(this.t("gAreaAsk")));
      if (rough) out.push(`<p class="dim">${this.t("gRough")}</p>`);
      return `<div class="guide">${out.join("")}</div>`;
    }
    /** Where the numbers come from and what they mean, behind a tap. */
    how(texts, guide = "") {
      const list = texts.filter(Boolean), open = !!this._how;
      if (!list.length && !guide) return "";
      return `<div class="changes"><button data-h="how" aria-expanded="${open}"><ha-icon icon="mdi:information-outline"></ha-icon><span><b>${this.t("howTitle")}</b></span><ha-icon icon="mdi:chevron-${open ? "up" : "down"}"></ha-icon></button>${open ? `<div>${guide}${guide && list.length ? `<b>${this.t("gData")}</b>` : ""}${list.map((x) => `<p class="dim">${x}</p>`).join("")}</div>` : ""}</div>`;
    }
    /** Asks for the facts of the house, from an admin who can give them. */
    askHome() {
      return !this.home().heating && this._hass.user?.is_admin ? `<button class="goto" data-h="home"><ha-icon icon="mdi:home-thermometer-outline"></ha-icon><span><b>${this.t("homeAsk")}</b><span class="dim">${this.t("homeAskWhy")}</span></span><ha-icon icon="mdi:chevron-right"></ha-icon></button>` : "";
    }
    draw(days, m, price, hint, W) {
      const H = 236, left = 28, right = 6, top = 10, bottom = 22, step = this.degrees() === "°F" ? 10 : 5, t = days.map((d) => d.t), low = Math.floor((Math.min(...t) - step / 5) / step) * step, high = Math.ceil((Math.max(...t) + step / 5) / step) * step;
      const known = m.slope !== undefined, marks = this.steps(Math.max(1, known ? this.usual(m, low) + m.band : 0, ...days.map((d) => d.kwh * 1.05))), most = marks.at(-1);
      const x = (v) => left + right + ((v - low) / (high - low)) * (W - left - 2 * right), y = (v) => H - bottom - (Math.max(0, v) / most) * (H - bottom - top);
      const every = Math.ceil((high - low) / step / Math.max(2, Math.floor((W - left) / 44))) * step;
      let out = this.grid(W, left, y, marks, (v) => this.fmt(v, marks[1] < 1 ? 1 : 0));
      for (let v = Math.ceil(low / every) * every; v <= high + 1e-6; v += every) out += `<text x="${x(v)}" y="${H - 4}" text-anchor="${x(v) > W - 14 ? "end" : "middle"}">${this.deg(v)}</text>`;
      this._points = days.map((d) => ({ d, a: [x(d.t), y(d.kwh)] }));
      const last = this._points.at(-1), isLast = last.d.at + 43200000 > this.midnight(-1), dots = isLast ? this._points.slice(0, -1) : this._points;
      const bends = known ? [low, ...(m.limit > low && m.limit < high ? [m.limit] : []), high] : [];
      const line = (more, list = bends) => list.map((v) => `${x(v).toFixed(1)} ${y(this.usual(m, v) + more).toFixed(1)}`).join("L");
      if (known) out += `<path d="M${line(m.band)}L${line(-m.band, [...bends].reverse())}Z" style="fill:var(--buy);opacity:.16"/>`;
      out += dots.map(({ a }) => `<circle cx="${a[0].toFixed(1)}" cy="${a[1].toFixed(1)}" r="${days.length > 120 ? 3 : 4}" style="fill:var(--buy);opacity:.7"/>`).join("");
      if (known) out += `<path d="M${line(0)}" fill="none" style="stroke:var(--primary-text-color);stroke-width:2;stroke-linejoin:round"/>`;
      if (isLast) {
        const [px, py] = last.a, under = !known || last.d.kwh <= this.usual(m, last.d.t);
        if (known) out += `<path d="M${px} ${y(this.usual(m, last.d.t))}V${py}" style="stroke:var(--sun);stroke-width:2"/>`;
        // The label stays on the empty side of the line: under it on the left and over it on the right
        const corner = under && px < left + 92, side = under ? "end" : px > W - 90 ? "end" : "start";
        out += `<circle cx="${px}" cy="${py}" r="6.5" style="fill:var(--sun);stroke:var(--ha-card-background,var(--card-background-color,#fff));stroke-width:2"/><text class="s" x="${corner ? left + 4 : px + (under ? 6 : side === "end" ? -9 : 9)}" y="${corner && W < 300 ? H - bottom - 8 : Math.min(H - bottom - 6, Math.max(12, py + (under ? 21 : -10)))}" text-anchor="${corner ? "start" : side}">${esc(this.t("yesterday"))} ${this.kwh(last.d.kwh)} kWh</text>`;
      }
      const plot = `<div class="plot"><div class="axis"><span>${this.t("perDayAxis")}</span><span class="read"></span></div><svg class="day" viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${esc(this.t("coldD"))}">${out}<circle class="ring" data-at="a" r="8" hidden/></svg><div class="under">${this.t("outAxis")}</div></div>`;
      const house = this.house();
      if (!known) return `<p>${hint}</p>${plot}${house.html}${this.out(days)}${this.how([...house.how, this.notes(m)], house.guide)}${this.askHome()}`;
      let verdict = "";
      if (isLast) {
        const usual = this.usual(m, last.d.t), diff = last.d.kwh - usual, part = Math.round((Math.abs(diff) / Math.max(0.1, usual)) * 100), same = Math.abs(diff) <= m.band || !part;
        const [key, icon, colour] = same ? ["ySame", "mdi:check", "var(--success-color,#43a047)"] : diff < 0 ? ["yLess", "mdi:arrow-down", "var(--success-color,#43a047)"] : ["yMore", "mdi:arrow-up", "var(--warn)"];
        verdict = `<div class="verdict" style="--c:${colour}"><ha-icon icon="${icon}"></ha-icon><span><b>${this.t(key, { a: part })}</b><span class="dim">${this.t("yHow", { a: this.kwh(usual), b: this.kwh(last.d.kwh) })}</span></span></div>`;
      }
      return `<button class="big" data-e="${esc(this.fmi() ? this.e.energy_import || this.e.power_import : this._config.temperature)}">${this.fmt(m.slope, 1)}<small>kWh</small></button><p style="margin-top:4px">${price === null ? this.t("coldEach") : this.t("coldCost", { a: this.money(m.slope * price) })}</p>${plot}${verdict}${house.html}${this.out(days)}${this.how([...house.how, `${this.t("coldNote", { n: days.length })} ${this.notes(m)}`], house.guide)}${this.askHome()}`;
    }
  }
  class WeatherDays extends Weather {
    static key = "weather";
    static flat = true;
    static schema(t) { return [...super.schema(t), { name: "bars", help: "barsHow", default: 14, selector: { number: { min: 7, max: 31, step: 1, mode: "box" } } }]; }
    draw(days, m, price, hint, W) {
      const left = 28, first = this.midnight(-Math.min(this.count("bars", 14, 7, 31), Math.floor((W - left) / 11))), list = days.filter((d) => d.at + 43200000 > first), known = m.slope !== undefined;
      if (!list.length) return `<p class="dim">${this.t("coldNone")}</p>`;
      // A day without data keeps its empty place
      const place = (d) => Math.round((d.at - first) / 86400000), n = Math.round((this.midnight(0) - first) / 86400000), slot = (W - left) / n, x = (d) => left + slot * (place(d) + 0.5), wide = Math.min(24, slot - 2);
      const coldest = list.reduce((a, b) => (b.t < a.t ? b : a)), most = list.reduce((a, b) => (b.kwh > a.kwh ? b : a)), last = list.at(-1), far = (a, b) => Math.abs(x(a) - x(b)) > 30;
      const step = this.degrees() === "°F" ? 10 : 5, low = Math.min(...list.map((d) => d.t)), high = Math.max(...list.map((d) => d.t)), gap = Math.max(1, Math.ceil((high - low) / step / 3)) * step, H1 = 104;
      const y1 = (t) => 18 + ((high - t) / Math.max(step, high - low)) * (H1 - 42), lines = [];
      for (let v = Math.ceil(low / gap) * gap; v <= high + 1e-6; v += gap) lines.push(v);
      let up = this.grid(W, left, y1, lines, (v) => this.deg(v)), run = "", before = null;
      for (const d of list) { run += `${before !== null && place(d) - before === 1 ? "L" : "M"}${x(d).toFixed(1)} ${y1(d.t).toFixed(1)}`; before = place(d); }
      up += `<path d="${run}" fill="none" style="stroke:var(--sun);stroke-width:2;stroke-linejoin:round;stroke-linecap:round"/>`;
      const dot = (d, below) => `<circle cx="${x(d)}" cy="${y1(d.t)}" r="4.5" style="fill:var(--sun)"/><text class="s" x="${Math.min(W - 2, x(d) + 12)}" y="${y1(d.t) + (below ? 19 : -10)}" text-anchor="end">${this.deg(d.t)}</text>`;
      up += dot(coldest, true) + (far(last, coldest) ? dot(last, false) : "");
      const H2 = 176, marks = this.steps(Math.max(1, most.kwh), 3), y2 = (v) => H2 - 20 - (v / Math.max(marks.at(-1), most.kwh)) * (H2 - 40), every = Math.max(1, Math.ceil(34 / slot));
      let down = this.grid(W, left, y2, marks, (v) => this.fmt(v, marks[1] < 1 ? 1 : 0));
      const block = (px, from, to, colour, round) => { const a = y2(from), b = y2(to), h = a - b, r = round ? Math.min(3, h, wide / 2) : 0; return h < 0.5 ? "" : `<path d="M${px - wide / 2} ${a}V${b + r}q0 ${-r} ${r} ${-r}h${wide - 2 * r}q${r} 0 ${r} ${r}V${a}Z" style="fill:${colour}"/>`; };
      for (const d of list) {
        const cold = known ? this.cold(m, d) : 0, rest = d.kwh - cold, seam = cold && rest ? (2 * marks.at(-1)) / (H2 - 40) : 0;
        down += block(x(d), 0, rest, known ? "var(--state-inactive-color,#9e9e9e)" : "var(--buy)", !cold) + block(x(d), Math.min(d.kwh, rest + seam), d.kwh, "var(--buy)", true);
      }
      for (let i = n - 1; i >= 0; i -= every) down += `<text x="${Math.min(left + slot * (i + 0.5), W - 13)}" y="${H2 - 4}" text-anchor="middle">${esc(this.dateText(first + i * 86400000 + 43200000))}</text>`;
      const value = (d) => `<text class="s" x="${x(d)}" y="${y2(d.kwh) - 5}" text-anchor="middle">${this.kwh(d.kwh)}</text>`;
      down += value(most) + (far(last, most) ? value(last) : "");
      this._points = list.map((d) => ({ d, a: [x(d), y1(d.t)] }));
      const plot = `<div class="plot"><div class="axis"><span>${this.t("outside")}, ${this.degrees()}</span><span class="read"></span></div><svg class="day" viewBox="0 0 ${W} ${H1}" height="${H1}" aria-hidden="true">${up}<circle class="ring" data-at="a" r="7" hidden/></svg><div class="axis"><span>${this.t("power24")}</span></div><svg class="day" viewBox="0 0 ${W} ${H2}" height="${H2}" role="img" aria-label="${esc(this.t("weatherD"))}">${down}</svg></div>`;
      const text = this.t(coldest === most ? "coldestMost" : "coldest", { d: esc(this.dateText(coldest.at + 43200000)), t: this.deg(coldest.t), a: this.kwh(coldest.kwh) });
      if (!known) return `<p>${hint}</p>${plot}${this.out(list)}<p class="dim">${text} ${this.notes(m)}</p>`;
      const cold = list.reduce((a, d) => a + this.cold(m, d), 0), all = list.reduce((a, d) => a + d.kwh, 0), fixed = /fixed$/.test(this._hass.states[this.e.price]?.attributes.origin || "");
      // A spot price is often higher on cold days, so each day has its own
      const cost = price === null ? null : list.reduce((a, d) => a + this.cold(m, d) * (fixed ? price : d.price ?? price), 0);
      const key = (colour, name) => `<span><i style="width:12px;height:12px;border-radius:3px;background:${colour}"></i>${this.t(name)}</span>`;
      return `<button class="big" data-e="${esc(this.fmi() ? this.e.energy_import || this.e.power_import : this._config.temperature)}">${this.fmt((cold / Math.max(0.1, all)) * 100, 0)}<small>%</small></button><p style="margin-top:4px">${this.t(cost === null ? "share" : "shareCost", { n: list.length, a: this.kwh(cold), b: cost === null ? "" : this.money(cost, cost < 10 ? 2 : 0) })}</p>${plot}<div class="key">${key("var(--buy)", "coldPart")}${key("var(--state-inactive-color,#9e9e9e)", "restPart")}</div>${this.out(list)}<p class="dim">${text} ${this.notes(m)}</p>`;
    }
  }

  window.customCards = window.customCards || [];
  for (const [tag, cls, key, trait] of [
    ["sahkotaulu-card", Board, "board", "power_import"],
    ["sahkotaulu-now-card", Now, "now_", "power_import"],
    ["sahkotaulu-swing-card", Swing, "swing", "power_import"],
    ["sahkotaulu-fit-card", Fit, "fit", "free_current"],
    ["sahkotaulu-appliances-card", Appliances, "appl", "power_l1"],
    ["sahkotaulu-flow-card", Flow, "flow", "power_import"],
    ["sahkotaulu-voltage-card", Volt, "volt", "voltage_l1"],
    ["sahkotaulu-clock-card", Clock, "clock", "power_import"],
    ["sahkotaulu-peak-card", Peak, "peak", "hour_forecast"],
    ["sahkotaulu-receipt-card", Receipt, "receipt", "power_import"],
    ["sahkotaulu-base-card", BaseLoad, "base", "power_import"],
    ["sahkotaulu-cold-card", Cold, "cold", "power_import"],
    ["sahkotaulu-weather-card", WeatherDays, "weather", "power_import"],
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
        const device = e?.platform === DOMAIN && meterOf(hass, e.device_id);
        if (!device || !entitiesOf(hass, device)[trait]) return null;
        return { config: { type: `custom:${tag}`, ...cls.getStubConfig(hass), device } };
      },
    });
  }

  /** A ready view: the same cards in an order that answers the most common questions first. */
  class Ready extends HTMLElement {
    static async generate(config, hass) {
      const t = TEXT[lang(hass)], device = meterOf(hass, config.device), e = entitiesOf(hass, device) || {}, has = (...keys) => keys.every((k) => e[k]);
      const card = (tag, more = {}) => ({ type: `custom:sahkotaulu-${tag}`, ...(device ? { device } : {}), ...more }), view = (key, path, icon, cards) => ({ title: t[key], path, icon, type: "sections", max_columns: 3, sections: cards.filter(Boolean).map((c) => ({ type: "grid", cards: [c] })) });
      const phases = has("power_l1", "power_l2", "power_l3"), pages = { today: "money", cheap: "money", hour: "use", ...(phases ? { now: "appliances", ask: "appliances" } : {}), ...(has("free_current") ? { room: "appliances" } : {}) };
      return { views: [
        view("viewNow", "now", "mdi:flash", [card("now-card", { pages }), card("card"), card("flow-card")]),
        ...(phases ? [view("viewApp", "appliances", "mdi:power-plug", [card("appliances-card"), has("free_current") && card("fit-card"), card("base-card")])] : []),
        view("viewMoney", "money", "mdi:cash", [card("receipt-card", Receipt.getStubConfig(hass)), card("clock-card"), has("hour_forecast") && card("peak-card")]),
        view("viewUse", "use", "mdi:chart-line", [card("swing-card"), has("voltage_l1") && card("voltage-card"), card("weather-card", WeatherDays.getStubConfig(hass)), card("cold-card", Cold.getStubConfig(hass))]),
      ] };
    }
  }
  const READY = "ll-strategy-dashboard-sahkotaulu";
  if (!customElements.get(READY)) {
    customElements.define(READY, Ready);
    window.customStrategies = window.customStrategies || [];
    const text = (k) => TEXT[lang(document.querySelector("home-assistant")?.hass)][k];
    window.customStrategies.push({ type: "sahkotaulu", strategyType: "dashboard", get name() { return text("board"); }, get description() { return text("dashD"); }, documentationURL: "https://github.com/PilcQ/ha-sahkotaulu" });
  }
})();
