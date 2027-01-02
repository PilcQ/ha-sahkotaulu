# Tehomaksu

[← Takaisin Sähkötaulun ohjeeseen](../README.md)

**Lyhyesti:** tehomaksu ei riipu siitä, kuinka paljon sähköä kulutat kuukaudessa, vaan siitä, kuinka paljon kulutat **yhden tunnin aikana**. Mitä useampi iso laite on päällä samaan aikaan, sitä suurempi maksu. Sähkötaulu näyttää maksun, varoittaa ennen kuin se nousee ja kertoo, paljonko tehoa pitää vähentää.

- [Mikä tehomaksu on?](#mikä-tehomaksu-on)
- [Koskeeko tehomaksu minua?](#koskeeko-tehomaksu-minua)
- [Vaihe 1: avaa asetukset](#vaihe-1-avaa-asetukset)
- [Vaihe 2: ota tehomaksu käyttöön](#vaihe-2-ota-tehomaksu-käyttöön)
- [Tai kokeile tulevaa tehomaksua](#tai-kokeile-tulevaa-tehomaksua)
- [Vaihe 3: valitse oma tehoraja](#vaihe-3-valitse-oma-tehoraja)
- [Vaihe 4: lue maksu korteista](#vaihe-4-lue-maksu-korteista)
- [Näin pidät maksun pienenä](#näin-pidät-maksun-pienenä)
- [Ilmoitus puhelimeen ennen kallista tuntia](#ilmoitus-puhelimeen-ennen-kallista-tuntia)
- [Sähköauton lataus katon alla](#sähköauton-lataus-katon-alla)
- [Tehomaksun sensorit](#tehomaksun-sensorit)
- [Korjaa kuukauden laskutusteho](#korjaa-kuukauden-laskutusteho)
- [Kysymyksiä tehomaksusta](#kysymyksiä-tehomaksusta)

## Mikä tehomaksu on?

Verkkoyhtiö laskee jokaisen tunnin **keskitehon** kilowatteina (kW). Se on sama luku kuin tunnissa kulunut sähkö: jos tunnin aikana kuluu 6 kWh, tunnin keskiteho on 6 kW. Lyhyt piikki ei siis vielä haittaa. Vedenkeitin vie 2 kW, mutta viidessä minuutissa se nostaa tunnin keskitehoa vain noin 0,2 kW.

Maksu lasketaan kuukauden korkeimmista tunneista:

> **tehomaksu = (laskutettava teho − kynnys) × hinta**

Kynnys on teho, josta ei makseta mitään. Kaikilla yhtiöillä sitä ei ole.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-idea.png" width="504" alt="Kiuas, auto ja liesi samaan aikaan: 12 kW ja tehomaksu 8 euroa. Samat laitteet peräkkäin: korkein tunti 6 kW ja tehomaksu 0 euroa.">

Kuvassa molempina iltoina kuluu sama 12 kWh. Esimerkin hinta on 2 €/kW ja maksuton raja 8 kW. Kun laitteet käyvät peräkkäin, tehomaksua ei tule.

**Mikä tunti ratkaisee?** Yhtiöillä on (ainakin) kolme tapaa. Oma tapasi lukee verkkoyhtiön hinnastossa.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-laskutus.png" width="669" alt="Kolme laskutusperustetta: kuukauden korkein tunti, kuukauden kolmanneksi korkein tunti ja 12 kuukauden korkein tunti">

- **Kuukauden korkein tunti:** yksikin korkea tunti määrää koko kuukauden maksun. Seuraava kuukausi alkaa alusta.
- **Kuukauden kolmanneksi korkein tunti:** kaksi korkeinta tuntia jää pois, joten yksi tai kaksi vahinkoa ei vielä maksa.
- **Viimeisten 12 kuukauden korkein tunti:** yksi korkea tunti vaikuttaa jopa vuoden ajan. Tässä tavassa huippujen välttäminen kannattaa eniten.

Joillakin yhtiöillä **yö on halvempi**: tunnin tehosta lasketaan vain osa, esimerkiksi 80 % klo 22–7. Silloin yön 10 kW laskutetaan 8 kW:na.

## Koskeeko tehomaksu minua?

Katso **sähkön siirron laskua** tai verkkoyhtiön hinnastoa. Jos siinä on rivi *tehomaksu* ja hinta muodossa **€/kW**, tehomaksu koskee sinua. Katso siirtolaskua, älä sähkön myyjän laskua.

| Tilanteesi | Tee näin |
|---|---|
| Laskussa on tehomaksu | [Ota tehomaksu käyttöön](#vaihe-2-ota-tehomaksu-käyttöön) |
| Laskussa ei ole tehomaksua | Voit [kokeilla tulevaa tehomaksua](#tai-kokeile-tulevaa-tehomaksua). Se ei muuta mitään kuitissa |
| Harkitset tuotetta, jossa on tehomaksu | [Vertaa tuotteita](#vertaa-toiseen-siirtotuotteeseen) omalla kulutuksellasi |

Näiden yhtiöiden tehomaksu on Sähkötaulussa valmiina, tarkista aina oikea hinta / sopimustyyppi:

| Yhtiö | Valitse siirtotavaksi | Mikä tunti ratkaisee | Kynnys | Yö |
|---|---|---|---|---|
| Helen Sähköverkko (aikasiirto) | Yösiirto | Kuukauden kolmanneksi korkein | Ei ole | 80 % |
| Kuopion Sähköverkko (aikasiirto) | Yösiirto | Kuukauden korkein | Ei ole | Ei alennusta |
| Lahti Energia Sähköverkko | Yleissiirto tai Yösiirto | 12 kuukauden korkein | Ei ole | Ei alennusta |

Muun yhtiön tehomaksun [annat itse](#jos-yhtiösi-hintoja-ei-ole-valmiina) hinnastosta.

## Vaihe 1: avaa asetukset

1. Avaa Home Assistantissa **Asetukset > Laitteet & palvelut > Sähkötaulu**.
2. Paina mittarin rivillä **ratasta**.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-1-ratas.png" width="480" alt="Sähkötaulun sivu, ratas mittarin rivillä merkitty numerolla 1">

3. Valitse avautuvasta luettelosta:
   - **Sähkön siirto ja vero & siirtoyhtiö** (kuvassa 1), jos sinulla on jo tehomaksu
   - **Tulevan tehomaksun simulointi** (kuvassa 2), jos haluat vain kokeilla.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-2-valikko.png" width="400" alt="Asetusten luettelo, siirto merkitty numerolla 1 ja simulointi numerolla 2">

Asetuksia voi muuttaa vain ylläpitäjä.

## Vaihe 2: ota tehomaksu käyttöön

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-3-siirto.png" width="400" alt="Siirron asetukset, täytettävät kohdat numeroitu 1–5">

1. **Siirtotapa:** valitse sama kuin laskussasi. Helenin ja Kuopion *aikasiirto* on tässä **Yösiirto**.
2. **Siirtoyhtiö:** valitse luettelosta tai kirjoita nimi.
3. **Pääsulake:** yhden vaiheen koko, esimerkiksi 25, jos sulakkeesi on 3 × 25 A. Koko lukee sähkösopimuksessa ja sähkökeskuksessa.
4. **Tuotteessa on tehomaksu:** laita päälle. Tämä unohtuu helpoimmin.
5. Paina **Lähetä**.

Jos yhtiösi tehomaksu on valmiina, näet hinnat:

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-4-hinnat.png" width="400" alt="Löytyneet hinnat, hintarivi merkitty numerolla 1 ja hyväksyminen numerolla 2">

1. **Vertaa hintoja laskuusi.** Rivin viimeinen luku on tehomaksu, kuvassa 1,97 €/kW. Jos se puuttuu, sulje ikkuna, aloita vaihe alusta ja tarkista edellisen kuvan kohdat 1, 2 ja 4.
2. Paina **Käytä näitä ja vaihda hinta alkamispäivänä**. Kun yhtiö muuttaa hintaa ja muutos on lisätty Sähkötaulun hintoihin, uusi hinta vaihtuu itsestään.

Jos siirto oli annettu jo aiemmin, Sähkötaulu voi vielä kysyä, vaihtuiko sopimus vai korjasitko vain tietoja. Siirry sitten [vaiheeseen 3](#vaihe-3-valitse-oma-tehoraja).

### Jos yhtiösi hintoja ei ole valmiina

Hintakenttien alla kysytään tehomaksusta neljä asiaa. Kaikki löytyvät verkkoyhtiön hinnastosta.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-5-oma.png" width="400" alt="Tehomaksun omat kentät numeroituna 1–4">

1. **Tehomaksu:** hinta kilowatilta kuukaudessa, arvonlisävero mukana.
2. **Kynnys:** teho, josta ei makseta. **Kirjoita 0, jos hinnastossa ei ole kynnystä.** Tyhjä kenttä tarkoittaa 8 kW, kun pääsulake on enintään 63 A.
3. **Mistä tunnista laskutetaan?** Valitse tapa, joka lukee hinnastossa.
4. **Yön teho laskutuksessa:** 100, jos yöllä ei ole alennusta. Jos yöllä lasketaan 80 % tehosta, kirjoita 80.

## Tai kokeile tulevaa tehomaksua

Energiaviraston määräys yhtenäistää tehomaksut **1.1.2029 alkaen**. Jos siirtotuotteessa on silloin tehomaksu ja pääsulake on enintään 3 × 63 A, maksu lasketaan kuukauden korkeimmasta 60 minuutin keskitehosta, ja ensimmäiset 8 kW ovat maksuttomia. Määräys ei tarkoita, että jokainen koti saa tehomaksun.

Simulointi laskee tämän maksun omasta kulutuksestasi. Näet etukäteen, maksaisitko mitään ja mistä tunneista.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-6-simulointi.png" width="400" alt="Simuloinnin asetukset, kohdat numeroitu 1–3">

1. Laita **Simuloi tulevaa 8 kW tehomaksua taustalla** päälle.
2. **Oletettu hinta** on 2,00 €/kW. Se on arvaus, ei minkään yhtiön ilmoittama hinta, ja voit vaihtaa sen.
3. Paina **Lähetä**.

Simulointi **ei muuta kuitin summaa**. Korteissa lukee silloin *simulointi*. Jos sinulla on oikea tehomaksu käytössä, simulointia ei näy valikossa.

## Vaihe 3: valitse oma tehoraja

Sähkötaulu vertaa jokaista tuntia **kattoon**. Katto on suurin näistä:

- kynnys, josta ei makseta
- teho, josta tässä kuussa maksetaan jo nyt. Saman tehoinen tunti ei enää nosta maksua.
- oma **Tunnin tehorajasi**, joka on aluksi 8 kW.

**Helenillä, Kuopiolla ja Lahdessa ei ole kynnystä.** Siellä maksu kertyy ensimmäisestä kilowatista, mutta Sähkötaulu varoittaa vasta 8 kW:n jälkeen. Jos haluat varoituksen aiemmin, pienennä rajaa:

1. Paina ratasta ja valitse **Pääsulake ja tehoraja**.
2. Kirjoita **Tunnin tehoraja** (kuvassa 1). Aloita vaikka 6 kW:sta. Jos varoituksia tulee jatkuvasti, nosta rajaa.
3. Paina **Lähetä**.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-raja.png" width="400" alt="Tunnin tehoraja merkitty numerolla 1">

Kun tehomaksussa on 8 kW:n kynnys tai käytät simulointia, voit jättää rajan ennalleen.

## Vaihe 4: lue maksu korteista

Näitä varten ei tarvitse asentaa mitään. Kortit löytyvät korttivalitsimesta nimellä, ja tehomaksu tulee niihin itsestään, kun se tai simulointi on päällä.

**Sähkötaulu-kortti: miten tämä tunti menee?**

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-palkin-osat.png" width="440" alt="Palkin osat: tumma osa on jo kulunut, haalea on ennuste, pystyviiva on katto">

- **Kirkas osa** on tässä tunnissa jo kulunut sähkö.
- **Haalea osa** on ennuste: näin paljon tunti kerää, jos kulutus jatkuu samana.
- **Pystyviiva** on katto. Pysy sen vasemmalla puolella.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-palkki.png" width="505" alt="Palkki neljässä tilanteessa: kaikki hyvin, katto uhkaa ylittyä, katto ylittyi ja yötunti">

| Väri | Mitä se tarkoittaa | Mitä teen? |
|---|---|---|
| Sininen | Tunti pysyy katon alla | Ei tarvitse tehdä mitään |
| Keltainen | Tunti on ylittämässä katon | Vähennä kulutusta tekstin verran tunnin loppuun asti |
| Punainen | Katto on jo ylittynyt | Vähennä silti, niin maksu nousee vähemmän |

Tunnin alussa väri voi käväistä keltaisena, koska ennuste on silloin epätarkka. Yöllä kortti kertoo myös, mikä osa tehosta laskutetaan. Kortin asetuksissa palkin voi näyttää aina, yhtenä rivinä tai ei koskaan (`show_power_fee_bar`: `auto`, `always`, `compact` tai `none`).

**Tuleeko kallis tunti? -kortti: mistä tunneista maksan?**

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-kortti-tunnit.png" width="671" alt="Kortti kolmella laskutusperusteella: kuukauden korkein tunti, kolmanneksi korkein tunti ja 12 kuukauden korkein tunti">

Kortin yläosassa on tämä tunti ja päivän tunnit, alaosassa kuukauden tehomaksu ja lasku, josta se tulee. Näkymä riippuu laskutusperusteesta:

- **Vasemmalla kuukauden korkein tunti:** kuukauden viisi korkeinta tuntia. Keltainen osa ylittää kynnyksen. Ylin tunti ratkaisee.
- **Keskellä kolmanneksi korkein tunti:** keltaisella reunattu tunti on se, josta maksetaan. Kuun merkki tarkoittaa yötuntia.
- **Oikealla 12 kuukauden korkein tunti:** keltainen kuukausi määrää maksun. Kortti kertoo, milloin se poistuu ja mihin maksu silloin laskee.

**Mahtuuko vielä? -kortti: voinko laittaa auton lataukseen nyt?**

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-kortti-mahtuuko-siirto.png" width="248" alt="Auton lataus mahtuu, mutta nostaisi siirron tehomaksua 3,19 euroa. Klo 19 alkaen maksu ei nouse.">

Kortti tarkistaa ensin pääsulakkeen ja sitten tehomaksun. Kuvassa auton lataus mahtuu sulakkeeseen, mutta rivi **Siirron tehomaksu +3,19 €/kk** kertoo, että se nostaisi tämän kuukauden siirtolaskua 3,19 €. Summa ei ole sähkön hintaa. Jos mahtuvan laitteen rivillä ei ole summaa, se ei nosta maksua nyt. Kun odottaa kello 19:ään, maksu ei nouse. Neuvo odottaa näkyy, kun tuntia on jäljellä enintään puoli tuntia.

**Sähkökuitti: paljonko tehomaksu on laskusta?**

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-kortti-kuitti.png" width="465" alt="Vasemmalla kuitti, jossa tehomaksu on omana rivinään. Oikealla simulointi, joka ei ole mukana summassa.">

- **Vasemmalla oikea tehomaksu:** oma rivi kuukauden ja vuoden summassa. Päivän ja viikon kuitissa sitä ei ole, koska maksu koskee koko kuukautta.
- **Oikealla simulointi:** summan alla, eikä mukana summassa.

Jos siirtosopimus vaihtuu kesken kuukauden, kummankin maksu lasketaan sen omilta päiviltä.

### Vertaa toiseen siirtotuotteeseen

Kuitti voi kertoa, olisiko saman yhtiön toinen siirtotuote sinulle halvempi. Paina ratasta, valitse **Vertaa toiseen siirtotuotteeseen** ja sitten tuote. Jos tuotetta ei ole luettelossa, valitse **Syötän hinnat itse**. Kohta näkyy, kun siirto on annettu.

Tulos näkyy kuukauden kuitissa summan alla, esimerkiksi *Yhtiösi Yleissiirto olisi tässä kuussa arviolta 9,40 € halvempi*. Mukana ovat siirto, perusmaksu ja tehomaksu. Katso ainakin yksi talvikuukausi ja yksi kesäkuukausi ennen kuin vaihdat tuotetta.

## Näin pidät maksun pienenä

- **Älä käytä isoja laitteita samalla tunnilla.** Isoja ovat esimerkiksi kiuas, sähköauton lataus, liesi ja uuni, lämminvesivaraaja, kuivausrumpu ja sähkölämmitys.
- **Siirrä aloitus seuraavalle tunnille.** Sähkötaulun tunti alkaa tasalta. Jos kiuas on ollut päällä puolesta, odota auton latauksen kanssa tasatuntiin.
- **Lyhennä päällekkäisyyttä.** Jos katto uhkaa ylittyä, jo puolen tunnin tauko yhdessä isossa laitteessa auttaa.
- **Lataa auto hitaammin ja pidempään.** 3,5 kW kahdeksan tuntia antaa saman kuin 7 kW neljä tuntia, mutta nostaa huippua puolet vähemmän.
- **Siirrä kulutusta yöhön**, jos yhtiösi laskuttaa yöllä vain osan tehosta.

Älä sammuta tehomaksun takia mitään, mikä on tarpeen turvallisuudelle tai estää putkia jäätymästä.

## Ilmoitus puhelimeen ennen kallista tuntia

Valmis automaatio lähettää ilmoituksen, kun tunti on ylittämässä katon. Viesti kertoo ennusteen, paljonko maksu nousisi, mikä opetettu laite vie eniten ja milloin seuraava tunti alkaa. Ilmoitus tulee enintään kerran tunnissa.

[![Tuo blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-sahkotaulu%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsahkotaulu%2Fkallis_tunti_ilmoitus.yaml)

1. Paina yllä olevaa painiketta ja hyväksy tuonti ([tiedosto](../blueprints/automation/sahkotaulu/kallis_tunti_ilmoitus.yaml)).
2. Luo pohjasta automaatio.
3. **Tehohuippu uhkaa:** valitse Sähkötaulun samanniminen sensori.
4. **Puhelimet:** valitse puhelimet, joissa on Home Assistant -sovellus.
5. Tallenna ja valitse automaation valikosta **Suorita toiminnot**. Puhelimeen tulee kokeilu.

Kohdassa **Lisävalinnat** voit vaihtaa kielen tai lisätä toiminnon, esimerkiksi lämminvesivaraajan tauon, jos sitä ohjataan Home Assistantista.

Jos teet automaation itse, käytä sensoria **Tehohuippu uhkaa**. Sen tila on *Ongelma*, kun tunti on ylittämässä katon, ja muuten *Ok*. Tunnin ensimmäiset 10 minuuttia eivät hälytä, koska lyhyt kuorma ehtii tasoittua.

## Sähköauton lataus katon alla

Valmis automaatio säätää latauksen virtaa minuutin välein niin, että tunti pysyy katon alla. Laturin virtaa pitää voida säätää Home Assistantista.

[![Tuo blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-sahkotaulu%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsahkotaulu%2Fautonlataus_katon_alla.yaml)

1. Paina yllä olevaa painiketta ja hyväksy tuonti ([tiedosto](../blueprints/automation/sahkotaulu/autonlataus_katon_alla.yaml)).
2. Luo pohjasta automaatio.
3. **Vapaa lopputunnin teho:** valitse Sähkötaulun samanniminen sensori.
4. **Laturin virta:** valitse laturisi säädettävä virta.
5. **Latauksen vaiheet:** 1 tai 3 sen mukaan, monellako vaiheella autosi latautuu.
6. **Pienin ja suurin virta:** aluksi 6 A ja 16 A. Suurin saa olla enintään se, minkä laturi ja sen sulake kestävät.
7. Tallenna.

**Automaatio ei valvo pääsulaketta eikä pysäytä latausta.** Pidä laturin oma kuormanhallinta käytössä. Lataus jatkuu pienimmällä virralla, vaikka katto ylittyisi.

Saman voi kirjoittaa itse. Vaihda entiteetit omiksesi, ja kolmivaiheisessa latauksessa luku 230 on 690.

```yaml
triggers:
  - trigger: time_pattern
    minutes: "/1"
conditions:
  - condition: template
    value_template: "{{ state_attr('sensor.mittari_vapaa_lopputunnin_teho', 'change_kw') is number }}"
actions:
  - action: number.set_value
    target:
      entity_id: number.laturin_virta
    data:
      value: >
        {% set nyt = states('number.laturin_virta') | float(6) %}
        {% set muutos = state_attr('sensor.mittari_vapaa_lopputunnin_teho', 'change_kw') * 1000 / 230 %}
        {{ [6, [16, nyt + muutos] | min] | max | round(0, 'floor') }}
```

## Tehomaksun sensorit

Näitä tarvitset vain omiin automaatioihin. Ne tulevat mittarille, kun tehomaksu tai simulointi on päällä.

| Sensori | Mitä se kertoo | Esimerkki |
|---|---|---|
| **Aktiivinen tehokatto** | Tunnin keskiteho, jota ei kannata ylittää | 8 kW |
| **Vapaa lopputunnin teho** | Teho, jonka **koko koti** saa ottaa tunnin loppuun asti, enintään pääsulakkeen verran | 5,2 kW |
| **Kuukauden tehomaksu** | Maksu tähän mennessä. Simuloinnissa 0,00 € | 15,76 € |
| **Tehohuippu uhkaa** (aiemmin Tehomaksu leikkaus) | *Ongelma*, kun tunti on ylittämässä katon. Automaation koodissa tila on `on` | Ok |

Kaksi attribuuttia on hyödyllisiä:

- `change_kw` sensorissa *Vapaa lopputunnin teho*: paljonko tehoa voi lisätä **nykyiseen**. Miinusmerkki tarkoittaa, että tehoa pitää vähentää. Käytä sähköauton säätöön tätä, koska sensorin omassa luvussa on mukana kodin muu kulutus.
- `shadow_monthly_fee_eur` sensorissa *Kuukauden tehomaksu*: simuloitu maksu.

## Korjaa kuukauden laskutusteho

Kun otat tehomaksun käyttöön kesken kuukauden, Sähkötaulu arvioi aiemmat tunnit Home Assistantin tilastoista. Jos tilastoja ei ole, aiemmat tunnit puuttuvat. Tällä on väliä varsinkin silloin, kun yhtiösi laskuttaa 12 kuukauden korkeimmasta tunnista. Voit antaa oikean luvun itse:

1. Katso laskutusteho verkkoyhtiön laskusta tai sen verkkopalvelusta.
2. Avaa **Asetukset > Työkalut > Toiminnot** ja valitse **Korjaa kuukauden laskutusteho**.
3. Valitse mittari. Kirjoita kuukausi muodossa `2027-01` ja laskutusteho kilowatteina **ennen kynnyksen vähentämistä**.
4. Paina **Suorita toiminto**.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-korjaa.png" width="400" alt="Toiminto Korjaa kuukauden laskutusteho täytettynä">

Toiminto unohtaa valitun kuukauden aiemmat tunnit. Jos yhtiösi laskuttaa 12 kuukauden korkeimmasta tunnista, korjaa se kuukausi, jona korkein tunti oli. Luku 0 tyhjentää kuukauden.

## Kysymyksiä tehomaksusta

**Miksi kortit eivät näytä tehomaksua?** Tarkista, että siirron asetuksissa **Tuotteessa on tehomaksu** on päällä tai että simulointi on päällä. Sähkötaulu-kortin asetuksissa palkki ei saa olla valinnalla *Ei koskaan*.

**Miksi tehomaksu on 0 €?** Kaikki tunnit ovat kynnyksen alla, käytössä on simulointi tai kuukaudelta ei ole vielä kokonaista tuntia. Kun kolmanneksi korkein tunti ratkaisee, maksu alkaa vasta kolmannesta tunnista.

**Miksi maksu nousee, vaikka palkki on sininen?** Yhtiölläsi ei ole kynnystä, ja tunti on vielä oman tehorajasi alla. Pienennä [tehorajaa](#vaihe-3-valitse-oma-tehoraja), jos haluat varoituksen aiemmin.

**Laskeeko maksu, jos loppukuu on rauhallinen?** Ei. Maksu voi kuukauden aikana vain nousta tai pysyä samana. Uusi kuukausi alkaa alusta, paitsi jos yhtiösi laskuttaa 12 kuukauden korkeimmasta tunnista.

**Auttaako oma tuotanto?** Auttaa, kun aurinko paistaa. Sähkötaulu laskee verkosta ostetun tehon, ja oma myynti vähentää ostoa saman vartin sisällä.

**Miksi luku poikkeaa laskusta?** Sähkötaulun luvut ovat arvioita, ja lasku tulee verkkoyhtiön mittauksesta. Sähkötaulu laskee tunnit tasalta tasalle. Vuoden 2029 määräyksessä tunti on neljä peräkkäistä varttia, joten yhtiön tunti voi alkaa muulloinkin. Jos ero on suuri, tarkista kynnys, laskutusperuste ja yön osuus.

**Miten otan tehomaksun pois?** Avaa siirron asetukset ja ota **Tuotteessa on tehomaksu** pois. Simulointi otetaan pois omasta kohdastaan.
