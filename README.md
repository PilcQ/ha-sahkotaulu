# Sähkötaulu

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/brand/icon-64%402x.png" alt="Sähkötaulun kuvake" width="64">

[![Validate](https://github.com/PilcQ/ha-sahkotaulu/actions/workflows/validate.yml/badge.svg)](https://github.com/PilcQ/ha-sahkotaulu/actions/workflows/validate.yml)
[![Tests](https://github.com/PilcQ/ha-sahkotaulu/actions/workflows/tests.yml/badge.svg)](https://github.com/PilcQ/ha-sahkotaulu/actions/workflows/tests.yml)
[![Marketplace](https://img.shields.io/badge/Marketplace-Default-41BDF5)](https://my.home-assistant.io/redirect/hacs_repository/?owner=PilcQ&repository=ha-sahkotaulu&category=integration)
[![Release](https://img.shields.io/github/v/release/PilcQ/ha-sahkotaulu)](https://github.com/PilcQ/ha-sahkotaulu/releases)
[![License](https://img.shields.io/github/license/PilcQ/ha-sahkotaulu)](LICENSE)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.10%2B-18BCF2?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Installations](https://img.shields.io/github/downloads/PilcQ/ha-sahkotaulu/total?label=installations)](https://github.com/PilcQ/ha-sahkotaulu/releases)
[![Last commit](https://img.shields.io/github/last-commit/PilcQ/ha-sahkotaulu)](https://github.com/PilcQ/ha-sahkotaulu/commits)
[![Issues](https://img.shields.io/github/issues/PilcQ/ha-sahkotaulu)](https://github.com/PilcQ/ha-sahkotaulu/issues)
[![Stars](https://img.shields.io/github/stars/PilcQ/ha-sahkotaulu)](https://github.com/PilcQ/ha-sahkotaulu/stargazers)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-pilcq-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/pilcq)

Sähkötaulu näyttää kodin sähkön vaiheittain ja kertoo, mitä vielä mahtuu päälle. Tarvitset HAN-lukijan tai laitteen, joka tuo tiedot Home Assistantiin. **Kaikkien kolmen vaiheen tiedot tarvitaan.**

**Millä laitteilla tämä on testattu?** Integraatio on testattu Cozify HAN -lukijalla. Muita lukijoita, esimerkiksi HomeWizardia, ei ole vielä päästy kokeilemaan. Testikohteen sähkömittari on pihalla peltisessä sähkökaapissa, eikä WiFi kanna sinne laitteille, joihin ei saa lisäantennia tai Ethernet-kaapelia kaapin ulkopuolelle. Kokeilut jatkuvat kesällä, kun kaapin ovea voi pitää auki. Silloin HAN-porttia voi testata yksinkertaisemmillakin laitteilla.

*In English: a switchboard for Home Assistant. You need a HAN reader or a device that brings its data to Home Assistant. Data of all three phases is needed. Tested with a Cozify HAN; other readers have not been tried yet. The user interface is in Finnish and English.*

## Sisällys

- **Aloitus:** [Asennus](#asennus) · [Käyttöönotto](#käyttöönotto) · [Mitkä laitteet tunnistetaan parhaiten?](#mitkä-laitteet-tunnistetaan-parhaiten)
- **Hinta ja maksut:** [Sähkön hinta](#sähkön-hinta) · [Milloin kannattaa?](#milloin-kannattaa) · [Tehomaksu](#tehomaksu) · [Tuleeko kallis tunti?](#tuleeko-kallis-tunti) · [Sähkökuitti](#sähkökuitti)
- **Kortit:** [Kaikki kortit ja valmis näkymä](#kortit) · [Sähkö nyt](#sähkö-nyt) · [Kulutus ja ulkolämpötila](#kulutus-ja-ulkolämpötila) · [Oma tuotanto](#oma-tuotanto)
- **Omat laitteet:** [Laitteiden opettaminen](#laitteiden-tunnistus) · [Liesi ja sen levyt](#liesi-ja-sen-levyt) · [Osat ja ryhmät](#osat-ja-ryhmät) · [Laite näyttää olevan päällä, vaikka ei ole](#laite-näyttää-olevan-päällä-vaikka-ei-ole)
- **Turvallisuus:** [Mahdollinen nollavika](#mahdollinen-nollavika)
- **Sensorit ja automaatiot:** [Sensorit](#sensorit) · [Automaatiot](#automaatiot)
- **Apua:** [Vianetsintä](#vianetsintä) · [Tietolähde](#tietolähde) · [Poistaminen](#poistaminen) · [Tuki](#tuki)

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/kortit-kaikki.png" alt="Sähkötaulun kortit: sähkö nyt, laitteet, vaiheiden kuorma, mahtuuko vielä, jännitteet, halvin aika, sähkökuitti, kallis tunti, sähkön kulku ja yön kulutus" width="830">

Kuvassa on esimerkkitietoja. Sähkömittari ei tiedä yksittäisiä laitteita: nimetyt laitteet ovat joko Home Assistantin omia sensoreita, jotka valitset korttiin, tai [laitteita, jotka olet opettanut](#laitteiden-tunnistus).

## Mitkä laitteet tunnistetaan parhaiten?

**Suuret tehot ja suuret, äkilliset muutokset.** Mittari näkee vain koko kodin tehon vaiheittain, joten pieni laite hukkuu muuhun kulutukseen.

| Tunnistus | Millainen laite | Esimerkkejä |
|---|---|---|
| **Hyvä** | yli noin 500 W, käynnistyy ja sammuu kerralla | kiuas, lämminvesivaraaja, auton lataus, liesi (ei induktio), vedenkeitin |
| **Epävarma** | noin 300–500 W, tai lähes sama teho ja sama vaihe kuin toisella laitteella | pieni lämmitin; kahvinkeitin ja mikro |
| **Vain omalla tehosensorilla** | alle noin 300 W, tai teho muuttuu liukuen | valot, televisio, pieni ilmanvaihtokone, invertterilämpöpumppu, induktioliesi |

Laite, jolla on monta tehoa, sopii [ryhmäksi](#osat-ja-ryhmät), kun tehot eroavat toisistaan vähintään noin 500 W. Rajat on kokeiltu jäljitellyllä mittarilla, ja kotona niihin vaikuttaa muu kulutus. Laitteen oma tehosensori, esimerkiksi mittaava pistorasia, voi auttaa: [valitse se Home Assistantista](#laite-home-assistantista).

*In English: large loads that switch on and off at once are recognised best, above about 500 W. From 300 to 500 W it is uncertain. Smaller loads, and loads whose power changes gradually, such as an induction hob, need a power sensor of their own.*

## Asennus

**Marketplace:** Sähkötaulu on Marketplacen oletusluettelossa. Avaa Asetukset, Marketplace, hae nimellä Sähkötaulu, asenna se ja käynnistä Home Assistant uudelleen.

**Käsin:** lataa `sahkotaulu.zip` [julkaisuista](https://github.com/PilcQ/ha-sahkotaulu/releases), pura se kansioon `/config/custom_components/sahkotaulu/` ja käynnistä Home Assistant uudelleen.

## Käyttöönotto

Asetukset, Laitteet ja palvelut, Lisää integraatio, Sähkötaulu.

- **Cozify HAN** löytyy yleensä itsestään. Muuten anna sen osoite. Pääsulakkeen koko luetaan lukijasta. Lukijan oma sivu avautuu Sähkötaulu-kortin kulmasta ja laitteen sivulta, kun olet samassa verkossa.
- **Muu mittari:** valitse sensorit, jotka mittarilla on. Anna päämittarille kaikkien kolmen vaiheen teho, virta ja jännite. Asetuksissa pakollinen on vain kokonaisteho, mutta ilman vaiheita suurin osa korteista jää vajaiksi. Valitse myös, mittaako se koko taloa, tuotantoa vai yhtä laitetta tai ryhmää.

Jos pääsulaketta ei voi lukea mittarista, se kysytään seuraavaksi. Sen jälkeen voit antaa heti sähkön hinnan ja siirron. Voit myös valita **Teen sen myöhemmin**, sillä mittari on jo käytössä.

Integraation asetuksista voi muuttaa hinnan, siirron, pääsulakkeen, tunnin tehorajan, vikapalvelun numeron ja pienimmän uuden laitteen.

### Sähkön hinta

Integraation asetuksissa ovat kohdat **Sähkön hinta & sähköyhtiö**, **Sähkön siirto ja vero & siirtoyhtiö**, [**Vertaa toiseen siirtotuotteeseen**](#tehomaksu), [**Tulevan tehomaksun simulointi**](#tehomaksu), **Muokkaa sähkö- ja siirtosopimuksia**, **Pääsulake ja tehoraja**, [**Vikapalvelun numero**](#mahdollinen-nollavika) sekä **Uudet laitteet**. Näkyvissä ovat vain ne kohdat, joita sinun asetuksillasi voi käyttää. Milloin kannattaa -kortin rivi **Hinta nyt** näyttää, mistä hinta tulee, ja vie asetuksiin. Sähkökuitin alareunassa on linkki **Muuta hintoja ja maksuja**. Se avaa Sähkötaulun asetussivun: paina siellä ratasta ja valitse sähkön hinta tai siirto. Linkki näkyy vain ylläpitäjälle, koska muut käyttäjät eivät voi muuttaa asetuksia.

**Mistä sähkön hinta haetaan?**

- **Pörssihinta:** Suomen pörssisähkön varttihinnat arvonlisäveroineen. Toimii kaikilla mittareilla, eikä tunnuksia tarvita. Valitset, mistä hinnat haetaan **ensisijaisesti** ja mikä palvelu on **varalla**: [porssisahko.net](https://porssisahko.net/api), [spot-hinta.fi](https://spot-hinta.fi/) tai Cozify HAN, jos se on lisätty. Varalla olevaa käytetään, jos ensisijainen ei vastaa tai huomisen hinnat puuttuvat siitä vielä klo 15. Milloin kannattaa -kortin rivi **Hinta nyt** näyttää, kummasta hinta tuli. Hinnat haetaan yleensä kerran tai kaksi päivässä, ja huomisen hinnat tulevat noin klo 14.
- **Cozify HANissa valittu hinta:** käytössä heti. Hinta on se, jonka olet valinnut lukijan omalla sivulla: pörssihinta tai kiinteä hinta. Lukijassa tehty muutos näkyy noin viiden minuutin kuluessa.
- **Kiinteä hinta:** kirjoitat sopimuksen hinnan itse. Energiamaksulle, marginaalille ja muulle maksulle on omat kentät, ja Sähkötaulu laskee ne yhteen. Jos hinta muuttuu ajoittain, voit antaa uuden energiamaksun ja sen alkamispäivän etukäteen. Hinta vaihtuu silloin itsestään, ja aiemmat päivät säilyvät vanhalla hinnalla.
- **Muu hintasensori:** yksikkö voi olla esimerkiksi c/kWh, EUR/kWh tai EUR/MWh. Hinnassa pitää olla arvonlisävero mukana. Home Assistantin oma Nord Pool -sensori näyttää hinnan ilman arvonlisäveroa eikä kerro tulevia hintoja, joten valitse pörssisähkölle mieluummin **Pörssihinta**.

Samalla voit antaa **sähköyhtiön** nimen: valitse se luettelosta tai kirjoita itse, jos yhtiötä ei ole listalla. Nimi näkyy korteissa sähkön hinnan vieressä, kun siirto on annettu, ja aina Milloin kannattaa -kortissa, kun painat riviä Hinta nyt. Se ei hae hintaa eikä muuta sitä.

Samaan paikkaan voit antaa **sähkön kuukausimaksun**, jos sopimuksessasi on sellainen. Kuitti näyttää sähkön ja siirron kuukausimaksut omassa kohdassaan. Ne ovat mukana kuukauden ja vuoden summassa, mutta eivät päivän ja viikon summassa eivätkä laitteiden hinnoissa.

**Myyjän marginaali** kysytään seuraavassa ikkunassa, kun hinta on pörssihinta tai tulee Cozify HANista tai sensorista. Lukijan omissa asetuksissa ei ole marginaalia, joten anna se tässä, jos sinulla on pörssisähkö. Jos olet kirjoittanut marginaalin jo mukaan lukijan kiinteään hintaan, jätä kohta nollaksi.

**Sähkön siirto ja vero:** valitse siirtotapa, siirtoyhtiö ja pääsulake. Jos yhtiön hinnat ovat mukana, ne näkyvät valmiina, ja voit ottaa ne käyttöön yhdellä painalluksella. Silloin myös tiedossa oleva uusi hinta vaihtuu alkamispäivänään. Muista aina tarkistaa oman sähköverkkoyhtiösi oikea hinta.

Mukana ovat näiden yhtiöiden sulakepohjaiset tuotteet 63 A:n pääsulakkeeseen asti: Alva Sähköverkko, Caruna Espoo, Caruna, Elenia Verkko, Helen Sähköverkko, Järvi-Suomen Energia, Kuopion Sähköverkko, Kymenlaakson Sähköverkko, Lahti Energia Sähköverkko, Leppäkosken Sähkö, Oulun Energia Sähköverkko, PKS Sähkönsiirto, Pori Energia Sähköverkot, Savon Voima Verkko, Tampereen Energia Sähköverkko, Turku Energia Sähköverkot, Vaasan Sähköverkko ja Vantaan Energia Sähköverkot. Hinnat on koottu käsin yhtiöiden omista hinnastoista, joten **vertaa niitä laskuusi**. **Milloin kannattaa?** -kortti ja asetukset kertovat, milloin hinta on viimeksi tarkistettu yhtiön hinnastosta. Jos syötät hinnan itse, kortti näyttää päivän, jona viimeksi tallensit sen. Koottu hintatiedosto haetaan kerran vuorokaudessa tämän integraation GitHub-sivulta, ei siirtoyhtiöltä, eikä sinne lähetetä kulutustasi tai yhtiötäsi. Haun saa pois siirron asetuksista kohdasta **Seuraa yhtiön hintoja**. Helenin, Kuopion ja Lahden tuotteista mukana ovat myös ne, joissa on [tehomaksu](#tehomaksu). Kerros- ja rivitalossa kuukausimaksu voi olla pienempi, ja silloin sen voi syöttää itse.

**Oman hinnan voi aina syöttää itse**, eikä sitä muuteta kysymättä. Jos yhtiön hinta muuttuu sen jälkeen, kun tallensit omasi, saat ilmoituksen kohtaan **Asetukset > Korjaukset**. Siinä näkyvät oma hintasi sekä yhtiön vanha ja uusi hinta, ja valitset itse:

- **Ota uusi hinta käyttöön:** muuttuneet hinnat vaihtuvat alkamispäivästään alkaen, ja muut omat hintasi pysyvät. Alkamispäivää edeltävät kuitit eivät muutu.
- **Pidä oma hinta:** samasta muutoksesta ei kysytä uudelleen.
- **Tarkistan ensin:** mikään ei muutu, ja ilmoitus jää odottamaan.

Muiden yhtiöiden hinnat kopioidaan hinnastosta arvonlisäveroineen:

- **Siirtoyhtiö:** valitse Suomen verkkoyhtiöiden luettelosta tai kirjoita nimi itse. Nimi näkyy korteissa, jotta muistat, kenen hinnasto on kyseessä.
- **Siirtotapa:** yleissiirto, yösiirto (päivä klo 7–22) tai kausisiirto (talvipäivä marras–maaliskuussa maanantaista lauantaihin klo 7–22).
- **Siirron perusmaksu:** kuukausimaksu pääsulakkeen koon mukaan. Kuitti näyttää sen omana rivinään, eikä se nosta kilowattitunnin hintaa.
- **Sähkövero:** verkkoyhtiö laskuttaa sen yleensä siirtohinnan lisäksi. Suomessa se on kodeissa 2,92 c/kWh arvonlisäveroineen (1.4.2026 alkaen), ja luku on kentässä valmiina.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/milloin.png" alt="Milloin kannattaa -kortti: halvin aika, tulevien tuntien hinnat, säästö, hinta nyt ja mistä se tulee" width="270"> <img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/kuitti.png" alt="Kuukauden sähkökuitti: laitteiden kilowattitunnit ja eurot" width="270">

Kuitissa merkki ≈ tarkoittaa arviota. Jokainen tunti lasketaan sillä hinnalla, joka silloin oli käytössä. Jos lisäät siirron tai vaihdat hinnan kesken päivän, päivän aiemmat tunnit eivät muutu.

Hinta nyt ja sähkökuitti näyttävät sähkön, siirron ja veron erikseen. **Anna siirto ja vero vain kerran.** Jos kiinteässä hinnassasi tai hintasensorissasi on jo siirto mukana, vaihda siihen pelkkä sähkön hinta tai jätä siirto antamatta.

### Tehomaksu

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

#### Mikä tehomaksu on?

Verkkoyhtiö laskee jokaisen tunnin **keskitehon** kilowatteina (kW). Se on sama luku kuin tunnissa kulunut sähkö: jos tunnin aikana kuluu 6 kWh, tunnin keskiteho on 6 kW. Lyhyt piikki ei siis vielä haittaa. Vedenkeitin vie 2 kW, mutta viidessä minuutissa se nostaa tunnin keskitehoa vain noin 0,2 kW.

Maksu lasketaan kuukauden korkeimmista tunneista:

> **tehomaksu = (laskutettava teho − kynnys) × hinta**

Kynnys on teho, josta ei makseta mitään. Kaikilla yhtiöillä sitä ei ole.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-idea.png" width="520" alt="Kiuas, auto ja liesi samaan aikaan: 12 kW ja tehomaksu 8 euroa. Samat laitteet peräkkäin: korkein tunti 6 kW ja tehomaksu 0 euroa.">

Kuvassa molempina iltoina kuluu yhtä paljon sähköä. Kun laitteet käyvät peräkkäin, tehomaksua ei tule.

**Mikä tunti ratkaisee?** Yhtiöillä on (ainakin) kolme tapaa. Oma tapasi lukee verkkoyhtiön hinnastossa.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-laskutus.png" width="680" alt="Kolme laskutusperustetta: kuukauden korkein tunti, kuukauden kolmanneksi korkein tunti ja 12 kuukauden korkein tunti">

- **Kuukauden korkein tunti:** yksikin korkea tunti määrää koko kuukauden maksun. Seuraava kuukausi alkaa alusta.
- **Kuukauden kolmanneksi korkein tunti:** kaksi korkeinta tuntia jää pois, joten yksi tai kaksi vahinkoa ei vielä maksa.
- **Viimeisten 12 kuukauden korkein tunti:** yksi korkea tunti vaikuttaa jopa vuoden ajan. Tässä tavassa huippujen välttäminen kannattaa eniten.

Joillakin yhtiöillä **yö on halvempi**: tunnin tehosta lasketaan vain osa, esimerkiksi 80 % klo 22–7. Silloin yön 10 kW laskutetaan 8 kW:na.

#### Koskeeko tehomaksu minua?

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

#### Vaihe 1: avaa asetukset

1. Avaa Home Assistantissa **Asetukset > Laitteet & palvelut > Sähkötaulu**.
2. Paina mittarin rivillä **ratasta**.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-1-ratas.png" width="480" alt="Sähkötaulun sivu, ratas mittarin rivillä merkitty numerolla 1">

3. Valitse avautuvasta luettelosta:
   - **Sähkön siirto ja vero & siirtoyhtiö** (kuvassa 1), jos sinulla on jo tehomaksu
   - **Tulevan tehomaksun simulointi** (kuvassa 2), jos haluat vain kokeilla.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-2-valikko.png" width="400" alt="Asetusten luettelo, siirto merkitty numerolla 1 ja simulointi numerolla 2">

Asetuksia voi muuttaa vain ylläpitäjä.

#### Vaihe 2: ota tehomaksu käyttöön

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

##### Jos yhtiösi hintoja ei ole valmiina

Hintakenttien alla kysytään tehomaksusta neljä asiaa. Kaikki löytyvät verkkoyhtiön hinnastosta.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-5-oma.png" width="400" alt="Tehomaksun omat kentät numeroituna 1–4">

1. **Tehomaksu:** hinta kilowatilta kuukaudessa, arvonlisävero mukana.
2. **Kynnys:** teho, josta ei makseta. **Kirjoita 0, jos hinnastossa ei ole kynnystä.** Tyhjä kenttä tarkoittaa 8 kW, kun pääsulake on enintään 63 A.
3. **Mistä tunnista laskutetaan?** Valitse tapa, joka lukee hinnastossa.
4. **Yön teho laskutuksessa:** 100, jos yöllä ei ole alennusta. Jos yöllä lasketaan 80 % tehosta, kirjoita 80.

#### Tai kokeile tulevaa tehomaksua

Energiaviraston määräys yhtenäistää tehomaksut **1.1.2029 alkaen**. Jos siirtotuotteessa on silloin tehomaksu ja pääsulake on enintään 3 × 63 A, maksu lasketaan kuukauden korkeimmasta 60 minuutin keskitehosta, ja ensimmäiset 8 kW ovat maksuttomia. Määräys ei tarkoita, että jokainen koti saa tehomaksun.

Simulointi laskee tämän maksun omasta kulutuksestasi. Näet etukäteen, maksaisitko mitään ja mistä tunneista.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-6-simulointi.png" width="400" alt="Simuloinnin asetukset, kohdat numeroitu 1–3">

1. Laita **Simuloi tulevaa 8 kW tehomaksua taustalla** päälle.
2. **Oletettu hinta** on 2,00 €/kW. Se on arvaus, ei minkään yhtiön ilmoittama hinta, ja voit vaihtaa sen.
3. Paina **Lähetä**.

Simulointi **ei muuta kuitin summaa**. Korteissa lukee silloin *simulointi*. Jos sinulla on oikea tehomaksu käytössä, simulointia ei näy valikossa.

#### Vaihe 3: valitse oma tehoraja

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

#### Vaihe 4: lue maksu korteista

Näitä varten ei tarvitse asentaa mitään. Kortit löytyvät korttivalitsimesta nimellä, ja tehomaksu tulee niihin itsestään, kun se tai simulointi on päällä.

**Sähkötaulu-kortti: miten tämä tunti menee?**

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-palkin-osat.png" width="440" alt="Palkin osat: tumma osa on jo kulunut, haalea on ennuste, pystyviiva on katto">

- **Kirkas osa** on tässä tunnissa jo kulunut sähkö.
- **Haalea osa** on ennuste: näin paljon tunti kerää, jos kulutus jatkuu samana.
- **Pystyviiva** on katto. Pysy sen vasemmalla puolella.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-palkki.png" width="520" alt="Palkki neljässä tilanteessa: kaikki hyvin, katto uhkaa ylittyä, katto ylittyi ja yötunti">

| Väri | Mitä se tarkoittaa | Mitä teen? |
|---|---|---|
| Sininen | Tunti pysyy katon alla | Ei tarvitse tehdä mitään |
| Keltainen | Tunti on ylittämässä katon | Vähennä kulutusta tekstin verran tunnin loppuun asti |
| Punainen | Katto on jo ylittynyt | Vähennä silti, niin maksu nousee vähemmän |

Tunnin alussa väri voi käväistä keltaisena, koska ennuste on silloin epätarkka. Yöllä kortti kertoo myös, mikä osa tehosta laskutetaan. Kortin asetuksissa palkin voi näyttää aina, yhtenä rivinä tai ei koskaan (`show_power_fee_bar`: `auto`, `always`, `compact` tai `none`).

**Tuleeko kallis tunti? -kortti: mistä tunneista maksan?**

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-kortti-tunnit.png" width="680" alt="Kortti kolmella laskutusperusteella: kuukauden korkein tunti, kolmanneksi korkein tunti ja 12 kuukauden korkein tunti">

Kortin yläosassa on tämä tunti ja päivän tunnit, alaosassa kuukauden tehomaksu ja lasku, josta se tulee. Näkymä riippuu laskutusperusteesta:

- **Vasemmalla kuukauden korkein tunti:** kuukauden viisi korkeinta tuntia. Keltainen osa ylittää kynnyksen. Ylin tunti ratkaisee.
- **Keskellä kolmanneksi korkein tunti:** keltaisella reunattu tunti on se, josta maksetaan. Kuun merkki tarkoittaa yötuntia.
- **Oikealla 12 kuukauden korkein tunti:** keltainen kuukausi määrää maksun. Kortti kertoo, milloin se poistuu ja mihin maksu silloin laskee.

**Mahtuuko vielä? -kortti: voinko laittaa auton lataukseen nyt?**

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-kortti-mahtuuko.png" width="270" alt="Auton lataus mahtuu, mutta nostaisi tehomaksua 3,19 euroa. Klo 19 alkaen maksu ei nouse.">

Kortti tarkistaa ensin pääsulakkeen ja sitten tehomaksun. Kuvassa auton lataus mahtuu sulakkeeseen, mutta nostaisi maksua 3,19 €. Kun odottaa kello 19:ään, maksu ei nouse. Neuvo odottaa näkyy, kun tuntia on jäljellä enintään puoli tuntia.

**Sähkökuitti: paljonko tehomaksu on laskusta?**

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-kortti-kuitti.png" width="480" alt="Vasemmalla kuitti, jossa tehomaksu on omana rivinään. Oikealla simulointi, joka ei ole mukana summassa.">

- **Vasemmalla oikea tehomaksu:** oma rivi kuukauden ja vuoden summassa. Päivän ja viikon kuitissa sitä ei ole, koska maksu koskee koko kuukautta.
- **Oikealla simulointi:** summan alla, eikä mukana summassa.

Jos siirtosopimus vaihtuu kesken kuukauden, kummankin maksu lasketaan sen omilta päiviltä.

##### Vertaa toiseen siirtotuotteeseen

Kuitti voi kertoa, olisiko saman yhtiön toinen siirtotuote sinulle halvempi. Paina ratasta, valitse **Vertaa toiseen siirtotuotteeseen** ja sitten tuote. Jos tuotetta ei ole luettelossa, valitse **Syötän hinnat itse**. Kohta näkyy, kun siirto on annettu.

Tulos näkyy kuukauden kuitissa summan alla, esimerkiksi *Yhtiösi Yleissiirto olisi tässä kuussa arviolta 9,40 € halvempi*. Mukana ovat siirto, perusmaksu ja tehomaksu. Katso ainakin yksi talvikuukausi ja yksi kesäkuukausi ennen kuin vaihdat tuotetta.

#### Näin pidät maksun pienenä

- **Älä käytä isoja laitteita samalla tunnilla.** Isoja ovat esimerkiksi kiuas, sähköauton lataus, liesi ja uuni, lämminvesivaraaja, kuivausrumpu ja sähkölämmitys.
- **Siirrä aloitus seuraavalle tunnille.** Sähkötaulun tunti alkaa tasalta. Jos kiuas on ollut päällä puolesta, odota auton latauksen kanssa tasatuntiin.
- **Lyhennä päällekkäisyyttä.** Jos katto uhkaa ylittyä, jo puolen tunnin tauko yhdessä isossa laitteessa auttaa.
- **Lataa auto hitaammin ja pidempään.** 3,5 kW kahdeksan tuntia antaa saman kuin 7 kW neljä tuntia, mutta nostaa huippua puolet vähemmän.
- **Siirrä kulutusta yöhön**, jos yhtiösi laskuttaa yöllä vain osan tehosta.

Älä sammuta tehomaksun takia mitään, mikä on tarpeen turvallisuudelle tai estää putkia jäätymästä.

#### Ilmoitus puhelimeen ennen kallista tuntia

Sensorin **Tehomaksu leikkaus** tila on *Ongelma*, kun tunti on ylittämässä katon, ja muuten *Ok*. Tunnin ensimmäiset 10 minuuttia eivät hälytä, koska lyhyt kuorma ehtii tasoittua.

1. Avaa **Asetukset > Automaatiot & tilanteet** ja paina **Lisää automaatio**.
2. Lisää laukaisuehto **Tila muuttui**. Valitse entiteetti **Tehomaksu leikkaus** ja kohdetilaksi **Ongelma**.
3. Lisää toiminto, joka lähettää ilmoituksen, ja valitse puhelimesi.
4. Kirjoita viestiksi esimerkiksi *Tunti on ylittämässä tehokaton. Siirrä jokin iso laite seuraavalle tunnille.*
5. Tallenna.

Samalla laukaisuehdolla voit pysäyttää laitteen, esimerkiksi lämminvesivaraajan, jos sitä ohjataan Home Assistantista.

#### Sähköauton lataus katon alla

Valmis automaatio säätää latauksen virtaa minuutin välein niin, että tunti pysyy katon alla. Laturin virtaa pitää voida säätää Home Assistantista.

[![Tuo blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-sahkotaulu%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsahkotaulu%2Fautonlataus_katon_alla.yaml)

1. Paina yllä olevaa painiketta ja hyväksy tuonti ([tiedosto](blueprints/automation/sahkotaulu/autonlataus_katon_alla.yaml)).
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

#### Tehomaksun sensorit

Näitä tarvitset vain omiin automaatioihin. Ne tulevat mittarille, kun tehomaksu tai simulointi on päällä.

| Sensori | Mitä se kertoo | Esimerkki |
|---|---|---|
| **Aktiivinen tehokatto** | Tunnin keskiteho, jota ei kannata ylittää | 8 kW |
| **Vapaa lopputunnin teho** | Teho, jonka **koko koti** saa ottaa tunnin loppuun asti, enintään pääsulakkeen verran | 5,2 kW |
| **Kuukauden tehomaksu** | Maksu tähän mennessä. Simuloinnissa 0,00 € | 15,76 € |
| **Tehomaksu leikkaus** | *Ongelma*, kun tunti on ylittämässä katon. Automaation koodissa tila on `on` | Ok |

Kaksi attribuuttia on hyödyllisiä:

- `change_kw` sensorissa *Vapaa lopputunnin teho*: paljonko tehoa voi lisätä **nykyiseen**. Miinusmerkki tarkoittaa, että tehoa pitää vähentää. Käytä sähköauton säätöön tätä, koska sensorin omassa luvussa on mukana kodin muu kulutus.
- `shadow_monthly_fee_eur` sensorissa *Kuukauden tehomaksu*: simuloitu maksu.

#### Korjaa kuukauden laskutusteho

Kun otat tehomaksun käyttöön kesken kuukauden, Sähkötaulu arvioi aiemmat tunnit Home Assistantin tilastoista. Jos tilastoja ei ole, aiemmat tunnit puuttuvat. Tällä on väliä varsinkin silloin, kun yhtiösi laskuttaa 12 kuukauden korkeimmasta tunnista. Voit antaa oikean luvun itse:

1. Katso laskutusteho verkkoyhtiön laskusta tai sen verkkopalvelusta.
2. Avaa **Asetukset > Työkalut > Toiminnot** ja valitse **Korjaa kuukauden laskutusteho**.
3. Valitse mittari. Kirjoita kuukausi muodossa `2027-01` ja laskutusteho kilowatteina **ennen kynnyksen vähentämistä**.
4. Paina **Suorita toiminto**.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tehomaksu-korjaa.png" width="400" alt="Toiminto Korjaa kuukauden laskutusteho täytettynä">

Toiminto unohtaa valitun kuukauden aiemmat tunnit. Jos yhtiösi laskuttaa 12 kuukauden korkeimmasta tunnista, korjaa se kuukausi, jona korkein tunti oli. Luku 0 tyhjentää kuukauden.

#### Kysymyksiä tehomaksusta

**Miksi kortit eivät näytä tehomaksua?** Tarkista, että siirron asetuksissa **Tuotteessa on tehomaksu** on päällä tai että simulointi on päällä. Sähkötaulu-kortin asetuksissa palkki ei saa olla valinnalla *Ei koskaan*.

**Miksi tehomaksu on 0 €?** Kaikki tunnit ovat kynnyksen alla, käytössä on simulointi tai kuukaudelta ei ole vielä kokonaista tuntia. Kun kolmanneksi korkein tunti ratkaisee, maksu alkaa vasta kolmannesta tunnista.

**Miksi maksu nousee, vaikka palkki on sininen?** Yhtiölläsi ei ole kynnystä, ja tunti on vielä oman tehorajasi alla. Pienennä [tehorajaa](#vaihe-3-valitse-oma-tehoraja), jos haluat varoituksen aiemmin.

**Laskeeko maksu, jos loppukuu on rauhallinen?** Ei. Maksu voi kuukauden aikana vain nousta tai pysyä samana. Uusi kuukausi alkaa alusta, paitsi jos yhtiösi laskuttaa 12 kuukauden korkeimmasta tunnista.

**Auttaako oma tuotanto?** Auttaa, kun aurinko paistaa. Sähkötaulu laskee verkosta ostetun tehon, ja oma myynti vähentää ostoa saman vartin sisällä.

**Miksi luku poikkeaa laskusta?** Sähkötaulun luvut ovat arvioita, ja lasku tulee verkkoyhtiön mittauksesta. Sähkötaulu laskee tunnit tasalta tasalle. Vuoden 2029 määräyksessä tunti on neljä peräkkäistä varttia, joten yhtiön tunti voi alkaa muulloinkin. Jos ero on suuri, tarkista kynnys, laskutusperuste ja yön osuus.

**Miten otan tehomaksun pois?** Avaa siirron asetukset ja ota **Tuotteessa on tehomaksu** pois. Simulointi otetaan pois omasta kohdastaan.

## Kortit

Kortit tulevat integraation mukana ja löytyvät korttivalitsimesta.

| Kortti | Tyyppi |
|---|---|
| Sähkö nyt | `custom:sahkotaulu-now-card` |
| Sähkötaulu | `custom:sahkotaulu-card` |
| Laitteet | `custom:sahkotaulu-appliances-card` |
| Miten teho vaihtelee? | `custom:sahkotaulu-swing-card` |
| Mahtuuko vielä? | `custom:sahkotaulu-fit-card` |
| Mihin sähkö menee? | `custom:sahkotaulu-flow-card` |
| Onko sähkö kunnossa? | `custom:sahkotaulu-voltage-card` |
| Milloin kannattaa? | `custom:sahkotaulu-clock-card` |
| Tuleeko kallis tunti? | `custom:sahkotaulu-peak-card` |
| Sähkökuitti | `custom:sahkotaulu-receipt-card` |
| Mitä talo syö yöllä? | `custom:sahkotaulu-base-card` |
| Paljonko pakkanen vie? | `custom:sahkotaulu-cold-card` |
| Sää ja sähkö | `custom:sahkotaulu-weather-card` |

Kortit ovat oletuksena osion levyisiä. Leveyttä voi muuttaa kortin asettelusta.

Kortit käyttävät Home Assistantin teemaa ja Energia-näkymän värejä: sininen on ostettua, oranssi omaa tuotantoa ja violetti myytyä sähköä. Puhelimessa ne toimivat Home Assistantin omassa sovelluksessa, erillistä sovellusta ei ole.

**Valmis näkymä:** avaa **Asetukset > Kojelaudat > Lisää kojelauta** ja valitse kohdasta **Yhteisön kojelaudat** Sähkötaulu. Saat neljä sivua: nyt, laitteet, hinta ja kulutus. Omat näkymäsi eivät muutu. Näkymä muokkautuu mittarin mukaan, eli siinä ovat vain ne kortit, joihin mittarista on tietoa.

### Sähkö nyt

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/sahko-nyt.png" alt="Sähkö nyt -kortti: kaikki kunnossa, teho nyt, tämän päivän hinta, paljonko mahtuu vielä ja halvin aika" width="270">

Yksi kortti kertoo tärkeimmän:

- **Tila:** onko kaikki kunnossa ja mitä on tarkistettu. Kortti varoittaa, kun vaihe on lähellä pääsulaketta tai yli sen, jännite poikkeaa tai tunti on ylittämässä tehokaton. Tunnin ylityksestä se varoittaa vain, kun tehomaksu tai sen simulointi on päällä. Mahdollisesta nollaviasta näkyvät samat ohjeet kuin jännitekortissa.
- **Nyt:** teho ja suurin tunnettu laite, joka käy.
- **Tänään:** eurot ja kilowattitunnit. Kuukausimaksut eivät ole mukana.
- **Mahtuu vielä:** paljonko kuormitetuimmalle vaiheelle voi vielä lisätä.
- **Halvinta:** halvin aika tästä hetkestä eteenpäin. Kiinteällä hinnalla ruudussa on hinta nyt.

Ruutu, johon mittarista ei ole tietoa, jää pois. Napautus avaa sensorin tiedot tai sivun, jonka valitset kortin asetuksissa. Valmiissa näkymässä se avaa aiheen sivun.

### Milloin kannattaa?

Kortti näyttää jokaisen tulevan tunnin hinnan, myös huomisen, kun hinnat ovat tulleet noin kello 14. Halvin yhtenäinen jakso on korostettu. Sen pituus on oletuksena kolme tuntia, ja voit muuttaa sen kortin asetuksissa. Napauta palkkia tai liu'uta sormea niiden päällä, niin näet tunnin hinnan.

Säästö verrataan siihen, että käyttäisit saman sähkön heti. Jos olet opettanut auton latauksen tai lämminvesivaraajan, kortti laskee säästön sen teholla. Muuten esimerkkinä on 10 kWh. Alempana ovat tänään kulunut sähkö tunneittain ja **Hinta nyt**, jota painamalla näet, mistä hinta tulee.

Sähkötaulu-kortissa yksi ruutu on yksi ampeeri, suurilla pääsulakkeilla useampi. Kortti näyttää, ottaako laite sähköä, mutta ei tiedä sulakkeen tai kytkimen asentoa. **Lepäävä laite voi olla jännitteinen.** Kun termostaatti pitää laitetta hetken pois päältä, kortti kertoo sen olevan tauolla. Mittari ei erota taukoa sammutuksesta, joten teksti vaihtuu vasta, kun tauko venyy tavallista pidemmäksi.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/teho.png" alt="Miten teho vaihtelee?" width="500">

Miten teho vaihtelee -kortissa ovat vaiheet nyt, yksi päivä ja viikko. Valitsin **kW / A** vaihtaa luvut ja graafit. Jokaisen vaiheen viisari näyttää virran pääsulaketta vasten: keltainen alkaa 80 prosentista ja punainen pääsulakkeen koosta. Vaiheen napautus näyttää graafeissa vain sen, ja viikonpäivän napautus avaa sen päivän. Valitsin **Tänään / Eilen** vaihtaa päivän. Päivän graafista luetaan arvo osoittamalla. Ampeereina näytetään kuormitetuin vaihe, koska sulake on jokaisella vaiheella erikseen. Viikossa vaalea pylväs ulottuu pienimmästä suurimpaan ja tumma kattaa 80 % tunneista. `unit: A` avaa kortin ampeereina.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/virta.png" alt="Mihin sähkö menee?" width="270">

Mihin sähkö menee -kortin yläreunassa on viisari jokaiselle vaiheelle. Se näyttää vaiheen virran pääsulaketta vasten, ja alla on vaiheen teho. Viisareita on kolme, koska yhden vaiheen sulake voi olla täynnä, vaikka talon kokonaisteho on pieni. Koko talon teho on kohdassa *Verkko*. Viisarin napautus avaa vaiheen virran historian. Jos et halua viisareita, avaa kortin asetukset ja ota pois valinta **Näytä vaiheiden mittarit**, tai kirjoita korttiin `gauges: false`.

Laitteet, joilla on oma mittaus, saavat kortissa osuutensa ensin. Jos arvioitu laite ei enää mahdu talon tehoon, se on juuri sammunut: sen kohdalla näkyy hetken *Tunnistamaton*, kunnes seuraava lukema vahvistaa asian.

Mahtuuko vielä -kortissa valitaan laitteet, jotka halutaan päälle yhtä aikaa. Opetetut laitteet tulevat korttiin itsestään, ja niiden teho vaiheittain on se, joka mittarista on nähty. Kortin valmiit esimerkkilaitteet väistyvät, kun ensimmäinen laite on opetettu. Muita laitteita voi lisätä kortin asetuksista tai näin: Jos laitteelle annetaan tehosensori, tila varataan myös silloin, kun termostaatti pitää taukoa.

```yaml
type: custom:sahkotaulu-fit-card
loads:
  - name: Kiuas
    power: 6000
    phases: "3"
    entity: sensor.kiuas_teho
  - name: Keittotaso
    power: 3600
    phases: L1+L2
  - name: Auton lataus
    power: 3680
    phases: L1
```

Mahtuuko vielä -kortti olettaa 230 voltin jännitteen ja tehokertoimen 1, ja se laskee vain pääsulakkeen. Kuitti ja vuorokausikello käyttävät Home Assistantin tilastoja, joten ne täyttyvät asennuksesta alkaen.

Mitä talo syö yöllä -kortti tarvitsee vähintään yhden kokonaan mitatun yön. Iso luku on pohjakuorma: öiden matalimpien tuntitehojen mediaani. Jokainen palkki on yhden yön kulutus kello 0–6, ja kilowattitunnit lukevat palkissa. Nuoli ylös merkitsee yön, joka kulutti eniten, ja nuoli alas yön, joka kulutti vähiten. Kohdassa **Viime yönä** näet, minkä tunnin teho oli korkein ja minkä matalin. Palkkeja on 7. Voit valita kortin asetuksista kohdasta **Öiden määrä** 2–14 yötä tai kirjoittaa korttiin esimerkiksi `nights: 14`. Iso luku lasketaan samoista öistä.

Kortti näyttää myös kuvakkeina opetetut laitteet, jotka kävivät viime yönä kello 0–6, ja kunkin käyntiajan ja kilowattitunnit. Alla on koko kodin verkosta ottama energia samalta ajalta. Ryhmän energia tulee sen omasta sensorista. Muilla opetetuilla laitteilla se on arvio: tavallinen teho kertaa käyntiaika.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/yo.png" alt="Yön pohjakuorma, öiden kulutus palkkeina ja yöllä käyneet laitteet" width="150">

### Kulutus ja ulkolämpötila

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/saa.png" alt="Paljonko pakkanen vie? ja Sää ja sähkö: päivien kulutus ulkolämpötilaa vasten" width="500">

**Paljonko pakkanen vie** näyttää jokaisen päivän pisteenä. Mitä kylmempää on, sitä vasemmalla piste on, ja mitä enemmän sähköä kului, sitä ylempänä. Viiva on talosi tavallinen kulutus, ja iso luku kertoo, paljonko yksi kylmempi aste lisää päivän kulutusta. Eilinen on oranssi: näet, kuluiko sähköä säähän nähden tavalliseen tapaan, vähemmän vai enemmän.

**Sää ja sähkö** näyttää lämpötilan ja päivien kulutuksen allekkain. Palkin sininen osa on arvio siitä, mikä meni kylmyyteen, ja harmaa on muu kulutus.

Korttien asetukset:

- **Ulkolämpötila haetaan** (`weatherFrom`): omasta sensorista (`own`) tai Ilmatieteen laitoksen lähimmältä mittauspisteeltä (`fmi`). Piste valitaan Home Assistantin sijainnin mukaan, ja kortti näyttää sen nimen ja etäisyyden. Kodin sijaintia ei lähetetä. Mittauspisteen saa vain, jos se on enintään 100 km päässä.
- **Oma ulkolämpötilan sensori** (`temperature`): kenttä näkyy lähteen alla, kun lämpötila haetaan omasta sensorista. Sensorilla pitää olla tilastot, joten sää-entiteetti ei käy.
- **Vanhempi mittari** (`older`) täyttää päivät ennen Sähkötaulun asennusta, jos talon energiaa tai tehoa on mitattu jo aiemmin.
- **Jätä pois vertailusta** (`leave`): laitteet, joiden käyttö ei riipu säästä, esimerkiksi kiuas. Niiden energia vähennetään päivän kulutuksesta.
- **Vertailun päivät** (`compare`): monelta viime päivältä tavallinen kulutus lasketaan. Oletus on 365.
- **Päivien määrä** (`bars`, vain Sää ja sähkö): 7–31 palkkia, oletus 14.

```yaml
type: custom:sahkotaulu-cold-card
weatherFrom: own
temperature: sensor.ulkolampotila
leave:
  - sensor.kiuas_energia
```

Vertailu tehdään kokonaisina päivinä, koska talo reagoi pakkaseen hitaasti. Siihen tarvitaan vähintään 10 päivää ja 5 asteen ero kylmien ja lämpimien päivien välille. Luvut ovat arvioita. Lämmityksen raja löytyy vasta, kun myös lämpimiä päiviä on kertynyt, ja siihen asti kortti olettaa sen olevan +12 °C. Jos kodissa on omaa tuotantoa, kortit laskevat vain verkosta ostetun sähkön.

Ilmatieteen laitoksen lämpötilat ovat päivien keskiarvoja [avoimesta datasta](https://www.ilmatieteenlaitos.fi/avoin-data) (lisenssi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fi)). Eilisen tieto voi tulla vasta myöhemmin aamulla.

### Tuleeko kallis tunti?

Osa verkkoyhtiöistä laskuttaa kuukauden korkeimmista tunneista. [Tehomaksun ohje](#tehomaksu) neuvoo, miten maksun saa korttiin. Kortti näyttää päivän tunnit rajaa vasten, ennusteen tälle tunnille ja kuukauden korkeimman tunnin. Rajan voi muuttaa integraation asetuksista kohdasta **Pääsulake ja tehoraja**, ja se on aluksi 8 kW.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/kallis.png" alt="Rauhallinen tunti ja tunti, joka on ylittämässä rajan" width="340">

Kun tunti on ylittämässä rajan, kortti kertoo, mikä opetettu laite ottaa eniten tehoa ja kuinka kauan se voisi odottaa. Korkeimman tunnin alla ovat opetetut laitteet, jotka silloin kävivät.

### Sähkökuitti

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/kuitti-jaksot.png" alt="Sähkökuitti viikolta, kuukaudelta ja vuodelta" width="680">

Kuitti näyttää **päivän, viikon, kuukauden tai vuoden** sähkön laitteittain. Nuolilla pääset aiempiin jaksoihin, vaikka edelliseen kuukauteen. Pylväät kertovat, mikä päivä tai kuukausi maksoi eniten, ja pylvään napautus avaa sen.

- **Kuukausimaksut:** kuukauden ja vuoden summassa ovat mukana sähkön ja siirron kuukausimaksut. Silloin summaa voi verrata laskuun. Kuluvasta kuukaudesta lasketaan koko kuukauden maksu.
- **Mistä alkaen:** kuitti laskee Home Assistantin tilastoista, jotka alkavat integraation asennuksesta. Jos jakso jää vajaaksi, kuitti kertoo, mistä päivästä alkaen on laskettu.
- **Opetetut laitteet:** laite on mukana siitä päivästä, jona se opetettiin. Sitä ennen sen sähkö on kohdassa *Muu kulutus*.
- **Hinnan muutokset:** jokainen tunti lasketaan sillä hinnalla, joka oli silloin voimassa. Myös yhtiö, kuukausimaksut ja sähkövero ovat silloisia. Jos sopimus vaihtuu kesken kuukauden, kuukausimaksu lasketaan päivien mukaan molemmista.
- **Sopimuksen vaihtuminen:** kun muutat hintaa, yhtiötä, siirtotapaa tai pääsulaketta, asetukset kysyvät, vaihtuiko sopimus ja mistä päivästä alkaen, vai korjasitko vain tietoja. Vaihtuminen näkyy sen päivän, viikon, kuukauden ja vuoden kuitissa: piste on pylvään päällä, ja rivin napautus kertoo, mikä vaihtui. Kortin asetuksista listan saa näkymään aina avattuna.
- **Vanhat vaihdot:** ennen tätä toimintoa tapahtuneen vaihdon voit lisätä itse kohdassa *Asetukset → Muokkaa sähkö- ja siirtosopimuksia*. Samasta paikasta poistat väärän. Jo mitattujen tuntien kilowattituntihinnat eivät muutu.
- **Pörssisähkö:** viikko, kuukausi ja vuosi lasketaan tunnin keskihinnalla, joten summa voi poiketa laskusta hieman.

Kuitti on arvio. Laskusi perustuu aina verkkoyhtiön mittariin.

### Laitteiden tunnistus

Aluksi yhtään laitetta ei tunneta. Mittari näkee vain koko talon, mutta kun iso laite käynnistyy, vaiheiden teho hyppää laitteelle ominaisella tavalla.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/opetus.png" alt="Laitteen opettaminen" width="680">

> [!IMPORTANT]
> **Kahta samanlaista laitetta samalla vaiheella voi olla vaikea erottaa toisistaan.** Mittari näkee vain tehon ja vaiheen, ei laitetta.

Esimerkki: kun kahvinkeitin käynnistyy, mittari näkee "vaihe L2, +1,1 kW". Kun mikro käynnistyy, mittari voi nähdä aivan saman.

| Toinen laite | Kahvinkeitin: L2, 1,1 kW | Erottuuko? |
|---|---|---|
| Mikro: L2, 1,1 kW | sama vaihe, sama teho | **Ei varmasti** |
| Mikro: L1, 1,1 kW | eri vaihe | Kyllä |
| Vedenkeitin: L2, 2,0 kW | eri teho | Kyllä |
| Mikro mittaavassa pistorasiassa | oma mittari kertoo | Yleensä |

Myös keittolevy sekoittuu helposti muihin laitteisiin. Katso [Liesi ja sen levyt](#liesi-ja-sen-levyt).

Kortti varoittaa tällaisista laitteista. Kun jompikumpi käy, rivillä lukee esimerkiksi "Voi olla myös Mikro".

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/sekoittuvat.png" alt="Varoitus laitteista, jotka voivat sekoittua" width="270">

**Näin opetat laitteen**

1. Lisää Laitteet-kortti ja paina **Opeta laite**. Kun laitteita on jo opetettu, paina ensin plus-kuvaketta **Lisää**.
2. Valitse laite ja varmista, että se on pois päältä.
3. Käynnistä laite kolmen minuutin kuluessa ja hyväksy hyppy, jonka kortti näyttää.

Kuinka pienen laitteen voi opettaa?

| Laitteen teho yhdellä vaiheella | Opettaminen |
|---|---|
| **yli noin 500 W** | Toimii yleensä hyvin. |
| **noin 300–500 W** | Toimii, mutta tunnistus on epävarmempaa, koska muu kulutus sekoittuu siihen helpommin. Opeta laite, kun muu kulutus on tasaista. |
| **alle noin 300 W** | Kortti ei huomaa käynnistymistä. Laite tarvitsee oman mittarin, esimerkiksi mittaavan pistorasian. [Valitse laite Home Assistantista](#laite-home-assistantista), niin pienikin laite näkyy kortilla. |

Kolmivaiheisen laitteen teho jakautuu vaiheille, joten sen kokonaistehon pitää olla yli noin 900 W. Opetettu laite näkyy aina, vaikka sen teho olisi alle [ehdotusten rajan](#kuinka-pieniä-laitteita-ehdotetaan).

Kun tuntematon iso laite on ollut päällä minuutin, se näkyy kortin yläosassa kohdassa **Tuntematon laite on päällä**. Paina **Anna nimi**, jos tiedät, mikä se on. Laitetta ei tarvitse sammuttaa.

Lisäksi Sähkötaulu kysyy kuormista, jotka toistuvat eri päivinä tai monta kertaa saman päivän aikana. Kysymyksen alla näet palkkeina, milloin laite on viime päivinä käynyt. Näin löytyy myös laite, jota et voi käynnistää itse, esimerkiksi vakionopeuksinen lämpöpumppu. Sen teho saa hiipiä käynnin aikana. Annat nimen itse, ja voit vastata myös "En tiedä". Jos laite tunnistetaan väärin, katso [Laite näyttää olevan päällä, vaikka ei ole](#laite-näyttää-olevan-päällä-vaikka-ei-ole).

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/laitteet.png" alt="Kysymys ja tunnistetut laitteet" width="270">

#### Liesi ja sen levyt

Liesi on tunnistukselle vaikea laite, koska levyn teho ei pysy samana. Termostaatti katkoo sitä, ja pienellä asetuksella levy voi toimia vain osalla tehostaan. Silloin se voi näyttää mittarissa samalta kuin kahvinkeitin, vedenkeitin tai hiustenkuivaaja.

**Näin saat koko lieden kulutuksen yhdelle riville**

1. Paina **Opeta laite** ja valitse **Liesi tai uuni**.
2. Kytke yksi levy kerrallaan **täydelle teholle**, myös silloin, kun käytät yleensä pienempää asetusta. Sammuta levy, kun kortti pyytää.
3. Kun kaikki levyt on opetettu, paina **Valmis**.

Pidä laitteen nimessä sana **liesi**, **hella**, **levy** tai **keittotaso**. Siitä Sähkötaulu tietää, että laite katkoo tehoaan.

**Oletko jo opettanut levyt erikseen?** Avaa yksi levyistä listasta, paina **Lisää osia** ja **Siirrä opetettu laite tähän**, ja valitse toinen levy. Toista tämä jokaiselle levylle ja anna ryhmälle lopuksi nimeksi vaikka Hella.

> [!NOTE]
> Kun siirrät levyn ryhmään, sen omat sensorit, historia ja tähän asti laskettu energia poistuvat. Sen levyn energia, johon muut siirretään, säilyy ryhmällä. Levyt näkyvät jatkossa ryhmän osina.

**Mitä voit odottaa**

| Tilanne | Tunnistuuko? |
|---|---|
| Levy täydellä teholla | Yleensä hyvin |
| Levy ensin täydellä ja sitten pienemmällä | Yleensä hyvin. Uuden tehon oppiminen vie kolme lyhyttä jaksoa, ja kortti korjaa ne sen jälkeen levylle |
| Monta levyä yhtä aikaa | Koko lieden kulutus yleensä hyvin, mutta kortti voi näyttää väärän levyn |
| Levy heti pienellä asetuksella | Epävarmaa, ennen kuin levyn pienempi teho on opittu |
| Aivan pienin asetus | Osittain. Levy lämpenee vain muutaman sekunnin kerrallaan, eikä mittari aina ehdi nähdä sitä |
| Kahvinkeitin samalla vaiheella ruoanlaiton aikana tai heti sen jälkeen | Voi sekoittua |
| Induktioliesi | Ei luotettavasti, koska teho muuttuu portaattomasti |

Liedet ovat erilaisia, joten tulos vaihtelee kodeittain. Lieden oma tehosensori voi auttaa, varsinkin induktiolla: [valitse se Home Assistantista](#laite-home-assistantista). Liesi on yleensä kytketty kiinteästi, joten mittarin asentaa sähköasentaja.

Jos **Vedenkeitin** näyttää käyvän vähintään kolme lyhyttä kertaa peräkkäin, kyse on todennäköisesti levystä. Sähkötaulu siirtää käynnit silloin levylle tai tuntemattomalle laitteelle.

*In English: teach every plate at full power and keep the word cooker, stove, hob or hot plate in the name. Plates taught one by one can be moved into one appliance, but the moved ones lose their own sensors, history and energy so far. Induction hobs are not recognised reliably.*

#### Laitelista ja kuvakkeet

Listassa näkyvät riveinä laitteet, jotka ovat päällä tai tauolla, sekä 10 minuutin ajan ne, jotka juuri sammuivat. Muut lepäävät laitteet ovat kuvakkeina niiden alla. Napauta kuvaketta, niin näet laitteen tiedot ja painikkeet.

Rivin alussa on vaihe, jos laite käyttää yhtä tai kahta vaihetta. Kolmivaiheisesta laitteesta vaiheita ei luetella.

Rivin lopussa on kaksi energialukua. Ensimmäinen kertoo, paljonko laite on käyttänyt tällä käynnillä, tai viimeisimmällä, jos se on jo sammunut. Toinen, **kWh tänään**, on tämän vuorokauden kulutus keskiyöstä alkaen, ja siinä on mukana myös valmiustila. Jos luku ei ole vielä tiedossa, sitä ei näytetä: päivityksen jälkeen vuorokauden luku alkaa näkyä seuraavasta keskiyöstä.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/lista.png" alt="Laitelista, avattu laite ja kuvakkeen valinta" width="680">

Laitteelle tai ryhmälle voi kirjoittaa muistiinpanon, esimerkiksi mistä se koostuu: avaa laite ja paina **Lisää muistiinpano**. Teksti näkyy, kun laite on avattuna, ja enintään 500 merkkiä mahtuu. Ylläpitäjä voi muokata ja poistaa sen.

Kuvake tulee laitteen nimen perusteella. Voit vaihtaa sen: avaa laite, paina **Vaihda kuvake** ja valitse listasta. **Valitse nimen perusteella** palauttaa automaattisen kuvakkeen. Listassa on myös kysymysmerkki laitteelle, jota et vielä tunne.

Maatilan laitteet voi koota yhteen: paina **Lisää**, valitse **Luo ryhmä** ja **Maatila**, ja lisää osat. Ryhmä saa lehmän kuvakkeen, ja osat voit nimetä itse.

#### Kuinka pieniä laitteita ehdotetaan

Alle 500 watin tuntemattomia laitteita ei ehdoteta eikä näytetä, koska ne tunnistuvat epävarmasti. Ne ovat mukana kohdassa **Muu kulutus**. Raja näkyy Laitteet-kortin alareunassa.

1. Paina rajan vieressä olevaa rataskuvaketta. Integraation sivu avautuu.
2. Avaa integraation asetukset rataskuvakkeesta ja valitse **Uudet laitteet**.
3. Anna **Pienin uusi laite** watteina, vähintään 300.

Raja ei koske laitteita, jotka olet opettanut tai lisännyt sensorista. Ne näkyvät aina. Voit siis opettaa myös 300–500 W:n laitteen, vaikka kortti ei ehdota sitä. Jos ehdotuksia tulee liikaa, nosta rajaa.

#### Laite Home Assistantista

Laitetta, jolla on oma tehosensori, ei tarvitse opettaa. Se voi olla esimerkiksi pesukone mittaavassa pistorasiassa.

1. Paina plus-kuvaketta **Lisää** ja valitse **Valitse Home Assistantista**.
2. Valitse laite listasta. Tehosensorit ovat ensin, ja rivillä näkyy teho nyt.
3. Tarkista nimi ja paina **Lisää laite**.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/valitse-laite.png" alt="Laitteen valinta Home Assistantista kolmessa vaiheessa" width="680">

Myös yksittäinen valo tai kytkin sopii. Se ei kerro tehoaan, joten annat sen watteina, ja himmennys lasketaan arviona. Sähkötaulu näkee sensorista, milloin teho kuuluu tälle laitteelle, eikä sekoita sitä toiseen yhtä tehokkaaseen, kuten vedenkeittimeen.

#### Osat ja ryhmät

Uusi laite ja ryhmä lisätään plus-kuvakkeesta **Lisää**. Laitteessa voi olla osia, esimerkiksi lieden levyt, ja ryhmässä voi olla vaikka kodin koko valaistus. Kortilla näkyy yksi rivi, jonka alta osat saa auki, ja koko ryhmällä on yhteinen teho ja energia.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/ryhmat.png" alt="Liesi ja valaistus osineen" width="520">

- **Liesi:** valitse **Opeta laite** ja **Liesi tai uuni**. Kytke levyt täydelle teholle yksi kerrallaan. Sammuta levy, kun kortti pyytää, ja paina lopuksi **Valmis**.
- **Oma ryhmä:** paina **Luo ryhmä** ja anna sille nimi. Valitse sitten **Opeta osat yksi kerrallaan** tai **Valitse Home Assistantista**. Opetetut osat voit nimetä jälkeenpäin napauttamalla osaa.
- **Jo opetettu laite:** avaa se listasta ja paina **Lisää osia**. Laite säilyttää energiansa ja historiansa, ja siitä tulee ryhmän ensimmäinen osa.
- **Valaistus ja muut pienet kuormat:** paina **Luo ryhmä**, anna nimi ja valitse Home Assistantin valoja, kytkimiä ja tehosensoreita. Valolle ja kytkimelle annat tehon watteina. Himmennys lasketaan arviona. Voit muuttaa tehoa myöhemmin: avaa laite listasta ja paina **Muuta tehoa**. Jos osia on monta, napauta ensin osaa. Uusi teho lasketaan siitä eteenpäin, ja jo kertyneet kilowattitunnit säilyvät.
- **Laite, jolla on monta tehoa, esimerkiksi ilmalämpöpumppu tai lämpöpuhallin:** paina **Luo ryhmä**, anna nimeksi vaikka Ilmastointi ja valitse **Opeta osat yksi kerrallaan**. Käynnistä laite jokaisella teholla erikseen, kuten Kotona ja Tehostettu, ja sammuta se välissä. Tehon voi sen jälkeen vaihtaa myös suoraan toiseen. Tämä toimii, kun tehot ovat selvästi erilaiset, vähintään noin 500 wattia toisistaan. Kortti laskee tehon ja energian, mutta voi näyttää väärän osan nimen. Jos teho muuttuu liukuen tai laite on pieni, kuten useimmat ilmanvaihtokoneet, valitse ryhmään sen oma tehosensori.

Samassa ryhmässä voi olla opetettuja ja Home Assistantista valittuja osia. Kun termostaatti katkoo opetettua osaa, laite näkyy käynnissä vielä 10 minuuttia viimeisen osan sammumisesta. Usea levy voi olla päällä yhtä aikaa, samalla tai eri vaiheella, myös silloin kun ne syttyvät samalla hetkellä tai termostaatit katkovat niitä vuorotellen. Muutos näkyy kortilla 10–20 sekunnin viiveellä. Kaksi yhtä tehokasta levyä samalla vaiheella näkyy yhtenä osana, mutta molempien teho lasketaan. Induktiolieden teho vaihtelee, joten sen osia ei tunnisteta luotettavasti. Jos tuntematon kuorma toistuu lieden aikana, kortti kysyy, onko se lieden osa.

#### Mitä on käynyt

Laitteet-kortin toinen välilehti näyttää päivän kulutuksen neljänä osana: tuntemattomat, tunnetut, pohjakulutus ja muu kulutus. Jokaisen laitteen käynnit näkyvät aikajanalla. Tänään viiva ja kellonaika näyttävät nykyhetken, ja tuleva osa päivästä on haaleampi. Tuntemattomat on eroteltu tehon ja vaiheiden mukaan. Napauta tuntematonta ja anna sille nimi, niin sen aiemmatkin käynnit näkyvät nimellä. Jos kyseessä on jo tuttu laite, valitse se kohdasta **Sama laite kuin**, niin käynnit siirtyvät sille. Turhan tuntemattoman voi poistaa: sen kulutus siirtyy muuhun kulutukseen, ja jos sama kuorma käy uudelleen, se alkaa kertyä alusta.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/kaynnit.png" alt="Päivän käynnit aikajanalla" width="270">

- Käynnit muistetaan noin viikon.
- Pohjakulutus on arvio päivän pienimmistä viiden minuutin tehoista.
- Nimetyn laitteen teho- ja energiasensori alkaa nimeämisestä. Aiemmat käynnit näkyvät vain aikajanalla.

#### Laitteen jättäminen taustalle

Jos laitetta ei kannata tunnistaa, esimerkiksi kahvinkeitintä joka sekoittuu mikroon, jätä se taustalle.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/tausta.png" alt="Laitteen jättäminen taustalle ja palautus" width="480">

1. Avaa laite ja paina **Jätä taustalle**. Tuntemattoman kuorman voit jättää taustalle välilehdellä Mitä on käynyt.
2. Laite katoaa listasta ja muista korteista. Sen kulutus näkyy päivän kohdassa **Muu kulutus**, eikä kortti enää kysy siitä.
3. Kun haluat laitteen takaisin, avaa listan alta **Taustalla** ja paina **Tunnista taas**. Opetus, nimi ja energia ovat tallessa.

Taustalla oleva laite tunnistetaan yhä hiljaa, jotta sen käyntejä ei merkitä muille laitteille. Jos kaksi laitetta näyttää mittarista aivan samalta, käynti voi silti mennä väärälle. Oma mittaus, kuten mittaava pistorasia, voi auttaa.

#### Laite näyttää olevan päällä, vaikka ei ole

Mittari näkee vain tehon, ei laitetta. Jos kaksi laitetta ottaa saman tehon samalla vaiheella, ne voivat mennä sekaisin. Esimerkiksi pesukoneen lämmitysvastus voi näyttää vedenkeittimeltä.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/ei-ole-paalla.png" alt="Merkitse laite pois päältä" width="270">

**Korjaa heti**

1. Napauta Laitteet-kortissa laitetta, joka näyttää väärin olevan päällä.
2. Jos kortti ehdottaa oikeaa laitetta, esimerkiksi **Voi olla myös Hella**, paina **Vaihda: Hella**. Käynnissä oleva käynti ja sen energia siirtyvät sille. Aiemmat käynnit eivät muutu.
3. Muuten paina **Ei ole päällä**. Laitteen opetus ja nimi säilyvät.

**Vähennä sekaannuksia jatkossa**, jos oikealla laitteella on mittaava pistorasia tai muu tehosensori

1. Paina plus-kuvaketta **Lisää** ja sitten **Valitse Home Assistantista**.
2. Valitse laite listasta, tarkista nimi ja paina **Lisää laite**. [Katso kuvat](#laite-home-assistantista).

Sen jälkeen Sähkötaulu näkee sensorista, milloin teho kuuluu tälle laitteelle. Laitteet, joilla ei ole omaa mittausta, voivat silti sekoittua keskenään.

**Sähkötaulu ehdottaa liittämistä myös itse** versiosta 0.23.0 alkaen. Se vertaa tunnistettuja käyntejä Home Assistantin tehosensoreihin. Kun käynti alkaa ja loppuu samaan aikaan ja lähes samalla teholla kuin jokin sensori, kortti näyttää molemmat allekkain.

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/mittarin-ehdotus.png" alt="Kortti ehdottaa tiskikoneen mittarin liittämistä, koska uunille merkitty käynti näkyy samaan aikaan mittarissa" width="270">

- **Liitä:** laite saa oman rivin, ja sen teho tulee mittarista.
- **Mittaa laitetta Uuni:** sensori kuuluu laitteelle, jonka kortti jo tuntee. Laitteen teho tulee sen jälkeen mittarista eikä arviona.
- **Ei ole sama laite:** samaa paria ei ehdoteta uudelleen.

Mitään ei liitetä ilman lupaasi. Jo kertyneet kilowattitunnit eivät muutu. Ainakin viiden minuutin käynti riittää ehdotukseen, lyhyempiä tarvitaan kaksi. Ehdotus näkyy järjestelmänvalvojalle.

**Jos oikealla laitteella ei ole omaa mittaria**, opeta sekin Sähkötauluun. Kortti kertoo, jos se näyttää samalta kuin toinen laite. Kahta aivan samanlaista laitetta ei voi silloin erottaa varmasti.

#### Sensorit ja rajat

Laite saa oman teho- ja energiasensorin. Sähkötaulu-, Mihin sähkö menee- ja Sähkökuitti-kortit käyttävät opetettuja laitteita, jos et ole valinnut niihin omia sensoreita.

- Jokainen opetettu laite on Home Assistantissa oma laitteensa mittarin alla. Alueen, esimerkiksi Keittiö, voit valita laitteen sivulta kynäkuvakkeesta. Energianäkymä käyttää samaa aluetta.
- Tunnistetut luvut ovat arvioita, ja korteissa niiden edessä lukee "noin". Niitä ei käytetä vapaan virran laskemiseen eikä varoituksiin.
- Katso myös, [mitkä laitteet tunnistetaan parhaiten](#mitkä-laitteet-tunnistetaan-parhaiten).
- Kaksi samantehoista laitetta samalla vaiheella voi sekoittua. Kortti varoittaa siitä.
- Mittarin pitää antaa kaikkien kolmen vaiheen tehot. Vain päämittari tunnistaa laitteita.
- Opitut tiedot pysyvät Home Assistantissasi. Vain ylläpitäjä voi muuttaa niitä.

### Oma tuotanto

Paneelit peittävät kuormaa mittarilta: kun aurinko menee pilveen, verkko kantaa kaiken. Lisää siksi tuotanto omaksi mittarikseen roolilla Tuotanto ja anna sen tehot tai virrat vaiheittain. Silloin vapaa virta varautuu tuotannon loppumiseen. Jos vaiheita ei tiedetä, kortti kertoo, että luku on enimmäisarvo. Akkua ei vielä tueta.

### Mahdollinen nollavika

Nollavika on harvinainen mutta hengenvaarallinen. Jos yhden vaiheen jännite on yli 253 V ja toisen alle 207 V kahdessa lukemassa, Sähkötaulu varoittaa ja näyttää toimintaohjeet. Raja on tämän integraation oma arvio.

#### Ota varoitus käyttöön

1. **Valitse verkkoyhtiösi.** Avaa Asetukset, Laitteet ja palvelut, Sähkötaulu, ja valitse asetuksista **Sähkön siirto ja vero & siirtoyhtiö**. Yhtiön voi valita, vaikka et anna siirtohintoja.
2. **Tarkista vikapalvelun numero** saman valikon kohdassa **Vikapalvelun numero**. Se on valmiina 31 yhtiöltä, kun yhtiö on valittu. Muuten kenttä on tyhjä, ja kirjoitat numeron itse. Voit aina vaihtaa numeron.
3. **Lisää jännitekortti** näkymääsi. Se muuttuu itsestään punaiseksi.
4. **Luo ilmoitus puhelimeen** [valmiista pohjasta](#automaatiot). Valitse sensori ja kaikkien kotona asuvien puhelimet. Salli iPhonessa kriittiset ilmoitukset Home Assistant -sovellukselle.
5. **Kokeile:** paina jännitekortin alareunasta **Kokeile hälytystä**. Painike näkyy ylläpitäjälle. Kortti kysyy ensin vahvistuksen ja kertoo, jos automaatio puuttuu tai on pois päältä. Kortissa ja ilmoituksessa lukee KOKEILU, ja ilmoitus soi enintään 3 kertaa. Puhelimen soittopainike soittaa myös kokeilussa oikeaan numeroon.

Yhtiön nimi ja numero näkyvät ohjeen kohdassa 3 sekä kortissa että ilmoituksessa. Numerot on koottu yhtiöiden omilta sivuilta joulukuussa 2026, joten **tarkista omasi yhtiön sivulta**. Kun vaihdat yhtiötä, numero vaihtuu uuden yhtiön numeroksi tai tyhjenee.

Jos olet antanut numeron jo kortin asetuksiin tai automaatioon, se on yhä käytössä ja menee asetusten numeron edelle. Jos se on eri kuin asetuksissa, yhtiön nimeä ei näytetä. Tyhjennä se, niin käytössä on yksi yhteinen numero.

#### Jännitekortti

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/punainen.png" alt="Punainen jännitekortti: mahdollinen nollavika, viisi toimintaohjetta, verkkoyhtiön nimi ja numero sekä vaiheiden jännitteet" width="270">

Kortti palaa tavalliseksi, kun jännitteet ovat olleet kunnossa minuutin. Kuvan yhtiö, numero ja jännitteet ovat esimerkkejä.

Jos verkkoyhtiösi neuvoo toisin, noudata sen ohjetta. Ohjeita nollavian varalle antavat esimerkiksi [Caruna](https://caruna.fi/en/power-cuts/neutral-fault) ja [Elenia](https://www.elenia.fi/en/power-outages/fault-in-the-neutral-conductor).

#### Ilmoitus puhelimeen

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/nollavika.png" alt="Nollavikailmoitus lukitulla näytöllä ja avattuna: toimintaohjeet, verkkoyhtiön nimi ja numero, Soita vikapalveluun ja Kuittaa" width="480">

Kuva on hahmotelma, ja sen yhtiö ja numero ovat esimerkkejä.

- **Kriittinen ilmoitus:** se on tarkoitettu kuulumaan myös äänettömällä.
- **Toistuu:** ilmoitus soi 2 minuutin välein, kunnes joku painaa **Kuittaa**, enintään tunnin. Yhden kuittaus lopettaa äänen kaikista puhelimista. Ohjeet tulevat vielä kerran ilman ääntä.
- **Kuittaus lopettaa vain äänen.** Vaara ei ole ohi, ennen kuin verkkoyhtiö antaa luvan kytkeä sähköt.
- **Tarvitsee verkkoyhteyden:** jos netti tai Home Assistant on poikki, ilmoitusta ei tule.

**Jos toit pohjan ennen versiota 0.19.0,** tuo se uudelleen, koska ohjeteksti on pohjassa. Avaa Blueprintit, valitse pohjan valikosta uudelleentuonti ja tarkista kokeilulla, että teksti vaihtui. Automaatiosi valinnat säilyvät.

#### Oikea vika ja kokeilu

<img src="https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/docs/kokeilu.png" alt="Kokeile hälytystä: kortti kysyy vahvistuksen ja muuttuu sitten punaiseksi, yläreunassa lukee KOKEILU" width="500">

| Missä | Oikea vika | Kokeilu |
|---|---|---|
| Puhelin | Kriittinen ilmoitus ja ohjeet. Ilmoitus ei ole punainen. | Sama ilmoitus, alussa KOKEILU |
| Jännitekortti | Muuttuu punaiseksi ja näyttää ohjeet | Muuttuu minuutiksi punaiseksi, yläreunassa KOKEILU. Vain sillä laitteella, jolla painoit. |
| Home Assistantin ilmoitukset | Sama teksti kuin puhelimessa | Sama teksti, alussa KOKEILU |

Kokeilu ei muuta sensoria, ja oikea varoitus menee aina sen edelle. Voit kokeilla pelkkää ilmoitusta myös automaation valikosta kohdasta **Suorita toiminnot**.

Kortin punainen väri voi hävitä, vaikka puhelin soi yhä. Noudata silloinkin ohjeita.

Kortit ja ilmoitukset eivät korvaa sulaketta, suojalaitetta tai verkkoyhtiön valvontaa.

## Sensorit

- Osto- ja myyntiteho sekä teho, virta ja jännite vaiheittain
- Ostettu ja myyty energia Energia-näkymään
- Vapaa virta vaiheittain ja tiukimman vaiheen mukaan
- Tunnin ennuste: tunnin keskiteho, jos nykyinen kulutus jatkuu. Oma myynti vähentää ostoa saman vartin sisällä
- Kuukauden korkein tunti, vain alusta loppuun mitatuista tunneista
- Sähkön hinta nyt ja tiedossa olevat hinnat, mukana siirto ja vero, jos ne on annettu
- Siirtohinta nyt, jos se on annettu
- [Tehomaksun](#tehomaksu) katto, vapaa teho, maksu ja hälytys, jos tehomaksu tai sen simulointi on päällä
- Ylikuorma pääsulakkeella, kun vaihe on ollut rajan yli minuutin
- Mahdollinen nollavika
- Opetettujen laitteiden arvioitu teho ja energia

Sensori puuttuu, jos mittari ei anna sen tietoa.

## Automaatiot

**Vapaa virta vähissä** ([tiedosto](blueprints/automation/sahkotaulu/vapaa_virta_vahissa.yaml))

[![Tuo blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-sahkotaulu%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsahkotaulu%2Fvapaa_virta_vahissa.yaml)

**Mahdollinen nollavika** ([tiedosto](blueprints/automation/sahkotaulu/nollavika.yaml))

[![Tuo blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-sahkotaulu%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsahkotaulu%2Fnollavika.yaml)

**Tehohuippu tulossa** ([tiedosto](blueprints/automation/sahkotaulu/tehohuippu_tulossa.yaml))

[![Tuo blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FPilcQ%2Fha-sahkotaulu%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsahkotaulu%2Ftehohuippu_tulossa.yaml)

Paina painiketta, tuo blueprint, luo siitä automaatio ja valitse sensori ja toiminnot. Nollavian pohjassa toimintojen tilalla valitaan puhelimet, ja ilmoitus on valmiina.

## Tietolähde

Cozify HANin paikallinen [rajapinta](https://cozify.github.io/docs/files/han-1.0.html). Mittarin tiedot eivät lähde kotiverkosta. Integraatio vain lukee eikä muuta lukijan asetuksia. Tämä ei ole Cozifyn tuote.

Siirtoyhtiöiden valmiit hinnat ja sähkövero haetaan [GitHubista](custom_components/sahkotaulu/transfer_prices.json), jos olet valinnut ne. Kaikki hakevat saman tiedoston, joten GitHub näkee IP-osoitteesi mutta ei siirtoyhtiötäsi tai kulutustasi.

Pörssihinta haetaan palvelusta [porssisahko.net](https://porssisahko.net/api) tai [spot-hinta.fi](https://spot-hinta.fi/), jos olet valinnut sen. Palveluihin otetaan yhteyttä vain silloin, eikä niille lähetetä kulutustietoja. Ne ovat ilmaisia palveluja, joiden toimintaa ei taata, joten vertaa hintoja laskuusi.

## Vianetsintä

- **Laite näyttää olevan päällä, vaikka ei ole:** katso [kuvallinen ohje](#laite-näyttää-olevan-päällä-vaikka-ei-ole).
- **Lukijaan ei saada yhteyttä:** avaa selaimessa `http://LUKIJAN-OSOITE/han`. Jos osoite on vaihtunut, valitse integraation valikosta Määritä uudelleen.
- **Laitteet tunnistuvat huonosti päivityksen tai uudelleenkäynnistyksen jälkeen:** varmista, että käytössä on vähintään versio 0.22.1. Cozify HAN antaa suoran yhteyden vain muutamalle ohjelmalle kerrallaan. Jos muut ovat varanneet ne, Sähkötaulu kysyy lukemat itse noin 10 sekunnin välein eli yhtä usein kuin mittari ne antaa. Näet varatut yhteydet osoitteesta `http://LUKIJAN-OSOITE/health` kohdasta `sse`: `c` on käytössä ja `m` on enimmäismäärä.
- **Lokissa lukee "The stored file ... cannot be read":** laitteiden tai tehomaksun tallennetut tiedot olivat vioittuneet, ja mittari käynnistyi ilman niitä. Kopio jäi kansioon `/config/.storage/`, ja sen nimen lopussa on `.unreadable`. Jos opetetut laitteet katosivat, palauta varmuuskopio.
- **Kortti ei näy:** päivitä sivu näppäimillä Ctrl+F5.
- Liitä vikailmoitukseen integraation vianmääritystiedot. Niissä ei ole osoitteita tai tunnisteita.

## Poistaminen

Poista mittarit kohdasta Laitteet ja palvelut, poista Sähkötaulu Marketplacesta ja käynnistä Home Assistant uudelleen.

## Tuki

Viat ja toiveet: [GitHub Issues](https://github.com/PilcQ/ha-sahkotaulu/issues).

Jos Sähkötaulusta on sinulle iloa, voit tarjota kahvin: [buymeacoffee.com/pilcq](https://buymeacoffee.com/pilcq)

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-pilcq-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/pilcq)
