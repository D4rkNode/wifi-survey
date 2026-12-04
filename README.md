# Wi-Fi Survey

Lokal webapp der finder årsagen til dårligt Wi-Fi i boligen og anbefaler, hvad du skal rette.
Den måler, tegner huset, finder enheder automatisk og viser **live**, om det blev bedre, når du flytter et mesh-punkt.

Bygget efter ideen i artiklen "Internetproblemer og mesh-punkter" på ai-savvy.dk, men som et selvstændigt program, der kører uden AI.

## Start

**Testere og kolleger:** hent `WifiSurvey.exe` (eller `WifiSurvey-mac`) og dobbeltklik. Python er ikke nødvendig. Hvordan exe-filen bygges og udgives, står i [GITHUB.md](GITHUB.md).

Vil du køre fra koden:

Kræver kun Python 3.8+ (ingen pakker at installere).

**Nemmest: dobbeltklik**

- **Windows:** Pak zip-filen ud, og dobbeltklik på `Start-Windows.bat`. Mangler Python, installerer filen det selv (via winget, kun første gang). Luk derefter vinduet, og dobbeltklik igen.
- **Mac:** Dobbeltklik på `Start-Mac.command`. Første gang kan macOS spørge, om du vil åbne den (højreklik, *Åbn*).

Browseren åbner selv på `http://127.0.0.1:8765`. Luk startvinduet (eller tryk Ctrl+C) for at stoppe.

**Fra PowerShell (Windows)**

1. Installer Python, kun første gang. Luk og åbn PowerShell igen bagefter, ellers kender den ikke `python`:

   ```powershell
   winget install -e --id Python.Python.3.12
   ```

2. Pak zip-filen ud, og start programmet:

   ```powershell
   Expand-Archive -Path "$env:USERPROFILE\Downloads\wifi-diagnose.zip" -DestinationPath "$env:USERPROFILE\Documents" -Force
   cd "$env:USERPROFILE\Documents\wifi-diagnose"
   python wifi_diagnose.py
   ```

   Findes `python` ikke, så prøv `py wifi_diagnose.py`.

**Fra terminalen (Mac)**

- `python3 wifi_diagnose.py`
- **Prøv først uden at måle:** `python3 wifi_diagnose.py --demo` (eksempeldata og simuleret flytning). På Windows: `py wifi_diagnose.py --demo`, eller træk `--demo` efter `Start-Windows.bat` i en kommandoprompt.

## Sådan bruger du det

1. **Hus:** vælg etager (kun 1 plan, stue + 1. sal, kælder + stue + 1. sal, med loft). Tilføj rum, træk dem på plads og marker hvor hovedpunktet og mesh-punkterne står.
2. **Mål hvert rum:** stil dig i rummet med computeren og tryk *Mål her* (cirka 20 sek.). Det måler signal, svartid, pakketab, download og upload.
3. **Find fejlen:** får en prioriteret liste med årsag og konkrete trin.
4. **Flyt-guide:** vælg punktet og rummet du tester i, tag en før-værdi, flyt punktet og følg signalet live med graf og forskel i dB. Tryk til sidst *Mål efter flytning* for en før/efter-sammenligning.
5. **Enheder:** scanner netværket automatisk (ved start og hvert 5. minut) og viser alt, der er koblet på. Placér enhederne i rum.

6. **Kort (som Ekahau):** vælg etage, tryk *Importér plantegning* (JPG/PNG/SVG – en PDF gemmes først som billede). Sæt målestok ved at klikke to punkter og skrive afstanden. Vælg værktøj:
   - *Punkt:* stil dig et sted, klik på samme sted på kortet, og målingen sættes ind.
   - *Rute:* klik dine vejpunkter og gå ruten; målingerne fordeles automatisk langs den.
   - Med *Følg signalet live i punktet* (slået til som standard) viser kortet et live dBm-tal og en graf over de sidste sekunder, og punktet du har sat bliver ved med at opdatere sig som et glidende gennemsnit, indtil du trykker et nyt sted.
   - *Tegn vægge:* vælg materiale (beton 12 dB, mursten 8, gasbeton 6, træ/let væg 4, gips 3, glas/vindue 3) og tryk fra hjørne til hjørne. Højreklik eller Esc stopper kæden, *Slet væg* fjerner en enkelt. Vægge dæmper vægten af målepunkter på den anden side af væggen, så heatmappet knækker ved væggene i stedet for at flyde igennem.
   - *Afgrænsning:* tryk rundt langs ydervæggen og luk figuren. Heatmappet klippes til området; valgfrit kan du vise det, der slipper ud, svagt.
   - *AP:* placér hovedpunkt og mesh-punkter på planen. *Slet* fjerner målepunkter.
   Heatmappet tegnes for signal, hastighed eller svartid, evt. pr. AP. Lav flere målinger (fx "Før flytning" og "Efter flytning") og sammenlign dem side om side.
7. **Rapport:** danner en før/efter-rapport med heatmaps, nøgletal, rum-tabel, hvad der blev ændret og åbne fund. Brug *Udskriv* og gem som PDF.

Væggenes dB-værdier er typiske tal og bruges kun til at vægte interpolationen; de er ikke en simulering af udbredelsen som i Ekahaus prediktive model. Heatmappet er en interpolation mellem dine målepunkter, ikke en forudsigelse – jo flere punkter, jo mere troværdigt.

Indstillinger (tandhjulet): skriv dit abonnement ind, så hastigheden vurderes rigtigt.

## Projekter, menu og Planlæg (nyt)

- **Projekter:** hver kunde/adresse er et projekt med eget navn, kunde, adresse og note. Skift via rullemenuen øverst i venstre menu, eller under *Alle projekter*, hvor du kan oprette, duplikere, eksportere/importere (JSON inkl. plantegninger) og slette. Alt gemmes lokalt i `data/`, så du kan vende tilbage til kunden senere.
- **Menu:** Overblik · Opmåling (Plantegning, Rum, Enheder) · Analyse (Find fejlen, Flyt-guide) · Levering (Rapport) · Projekter/Indstillinger. *Rum* er stadig der til etager og rum; *Plantegning* er selve kortet.
- **Plantegning har to tilstande:** *Opmål* (mål punkter, heatmap af virkeligt signal) og *Planlæg* (placér Wi-Fi-punkter og vægge, og se den forudsagte dækning før du flytter noget).
- **Wi-Fi-punkter på kortet:** tre typer: hovedpunkt, kablet AP (hver AP på netværkskabel) og mesh-punkt. Vælg/opret et punkt, tryk på kortet, træk for at flytte. Navn, type, bånd (5/2,4 GHz) og sendestyrke kan ændres.
- **Krav:** Video/Teams (-67 dBm), Surf (-70), Tale/mange enheder (-62). *Vis kun opfyldt/ikke opfyldt* og *Trin-farver* giver Ekahau-lignende visninger.
- **Etager:** tilføj og omdøb etager direkte på Plantegning (+ Etage / Omdøb), hver med sin egen plantegning.
- **Find rum automatisk:** finder tykke vægge (tynd tekst og døre ignoreres), deler arealet ved smalle passager som døre, og bruger rumnavnene på tegningen (STUE, KØKKEN …) som frø, så åbne rum og rum uden fuld væg også deles. Teksten genkendes som tekstblokke i større skrift end målangivelserne, men læses ikke, så rummene hedder "Rum 1, 2 …", indtil du omdøber dem. Du får et farvet forslag, kan slå tekst-hjælpen fra/til, justere med skyderen, fjerne fejlfund og oprette rummene under Rum. Egne vægge og afgrænsning tæller med.
- **Rediger væg:** vælg en væg, træk i de runde ender for at gøre den længere eller kortere (tilstødende vægge følger med i hjørnet), træk i væggen for at flytte den, skift materiale eller slet (Delete). Længden vises, når målestokken er sat.
- **Opsætning i 6 trin:** Overblik viser *Din opsætning* (plantegning, rum, Wi-Fi-punkter, måling, fejlfinding, rapport) med fremdrift og en knap *Næste: …*, så en kollega kan se, hvad der mangler.
- **Rum hører til plantegningen:** *Rum* er ikke længere et separat menupunkt. Under *Plantegning* skifter du mellem *Tegning* og *Rumoversigt*. Punkter du måler på tegningen tæller automatisk som måling i det rum, de ligger i (hvis rummet er fundet på tegningen). Har rummet en fuld måling (med hastighed), bruges den i stedet.
- **Wi-Fi-punkter kan altid flyttes:** Mens du tegner vægge, afgrænsning eller noter, kan du trække et Wi-Fi-punkt direkte, uden først at vælge *Wi-Fi-punkter*.
- **Status i menuen:** nederst står *Gemt* (eller *Ikke gemt!*), og om du er på Wi-Fi (med signal) eller kabel.
- **Mål skala og Mål afstand:** Efter første tryk følger en gul linje musen og viser længden live. Andet tryk afslutter. *Mål skala* beder derefter om den rigtige længde i meter (Enter gemmer), og *Mål afstand* viser bare afstanden mellem to punkter. Hold Shift for en lige linje, Esc afbryder.
- **Hånd og højreklik på Wi-Fi-punkter:** Peger du på et Wi-Fi-punkt, får det en blå ring og musen bliver til en hånd (træk for at flytte). Højreklik åbner en menu med *Skift model …* (søgbar liste), type, bånd, montering, *Vender mod*, *Dupliker*, *Fjern fra kortet* og *Slet punkt*. Højreklik på tom flade afslutter stadig en væg-kæde. Esc lukker menuen.
- **Hurtige ikoner og væg-menu:** Peger du på et Wi-Fi-punkt, dukker tre små runde knapper op over det (skift model, flere valg, slet). Under *Rediger væg* gælder det samme for vægge (materiale og slet), og væggen fremhæves. Højreklik på en væg åbner en menu med materiale, *Ret ender og placering* og *Slet væg*.
- **Træk uden at klikke først:** Hold venstre museknap nede på et Wi-Fi-punkt og træk det rundt. Kortet kan ikke længere markere tekst eller starte en browser-træk, og et træk stopper, hvis siden ikke fik besked om, at knappen blev sluppet.
- **Dreje et Wi-Fi-punkt:** Retningspilen ved vægmodeller og retningsbestemte modeller er et håndtag. Træk i pilen for at dreje punktet (snapper til 5° og til 45°-retninger, Shift giver helt frie vinkler). Det virker i alle værktøjer og kan fortrydes.
- **Wi-Fi-modeller:** Vælg en UniFi-model (U6 Lite, U6+, U6 Pro, U6 Long-Range, U6 Enterprise, U6 Mesh, U6 In-Wall, U7 Lite, U7 Pro Max, U7 Long-Range, U7 Pro Wall, U7 In-Wall, U7 Mesh) for at hente sendestyrke og antennegevinst fra databladet (techspecs.ui.com). I EU er udstrålet effekt typisk begrænset til 20 dBm (2,4 GHz) og 23 dBm (5 GHz), så modelvalget ændrer dækningen mindre end placeringen. *Montering: Væg* giver et forenklet retningsmønster (fuld styrke forfra, cirka -3 dB i siden og -10 dB bagud). Hver model bruger nu Ubiquitis målte antennemønster fra .ant-filerne (help.ui.com, *AP Antenna Radiation Patterns*): azimut og elevation pr. bånd (5 og 2,4 GHz). Loftmodeller bruger azimut plus elevation (modtager ca. 1,7 m under punktet), vægmodeller (In-Wall, Pro Wall, U6 In-Wall) bruger elevationssnittet som vinkel fra fronten, og mesh-modeller bruger azimutmønstret. Retningen *Vender mod* har betydning for alle modeller. Forbehold: .ant-filernes nulpunkt for retning er antaget at pege op på tegningen ved *Op på tegningen*, og dreje med uret; tjek mod mærkerne på enheden i Ubiquitis billeder. 6 GHz og modeller uden i listen bruger stadig et enkelt mønster.
- **Fuldskærm:** knappen *Fuldskærm* på plantegningen skjuler menuen (Esc lukker).
- **Autogem:** alt gemmes med det samme, hver gang du ændrer noget. Nederst i menuen står *Gemt* (eller *Ikke gemt!* i rødt, hvis programmet ikke kan nås, og så prøver den igen hvert 4. sekund). Tryk F5 uden frygt: du lander på samme side, etage og tilstand. Lukker du fanen med ugemte ændringer, spørger browseren først.
- **Navngiv rum:** værktøjet *Navngiv rum* (under Rum) lader dig trykke på et rum på tegningen og vælge navn, med forslag som Stue, Køkken og Bryggers. Efter *Find rum automatisk* skifter programmet selv til det.
- **Noter** på tegningen (kommer med i rapporten) og **Fortryd** (knap eller Ctrl+Z).
- **Hastighedstest:** prøver servere i rækkefølge med fallback. Cloudflare måler både download og upload (typisk fra deres København-server). Hvis den ikke kan nås, bruges de danske servere hos Aalborg Universitet (dotsrc.org) og one.com, og som sidste udvej OVH i Frankrig. De tre sidste kan kun måle download. Vælg server under Indstillinger.
- **Dialogvinduer:** bekræftelser, navneindtastning og fejlbeskeder vises som programmets egne vinduer og aldrig som browserens standardpopup. Esc annullerer, Enter bekræfter, og fokus går tilbage, hvor du var. Browserens egen advarsel, når du lukker fanen med ugemte ændringer, kan ikke udskiftes (browserne tillader det ikke).
- **Standardetage:** en ny etage hedder *Grundplan*, hvis det er den første. Eksisterende projekter beholder deres egne etagenavne og kan omdøbes med *Omdøb etage*.
- **Vigtigt:** forudsigelsen er en simpel model (frirumstab + vægdæmpning), ikke Ekahau-niveau. Kalibrér med målinger (automatisk, hvis der findes en opmåling), og brug den som vejledning. Alt er testet i browser mod demodata, ikke på rigtig Windows/Mac-hardware.

## Arbejdsfladen på plantegningen (nyt)

- **Én tilstandsvælger** øverst: *Opmål*, *Planlæg* eller *Rumoversigt*.
- **Værktøjerne svæver på tegningen** som en smal ikonlinje til venstre. Hold musen over et ikon for at se navn og genvejstast.
- **Genvejstaster:** V tegn væg, E rediger væg, D slet væg, A Wi-Fi-punkter, M mål punkt (i Planlæg: mål afstand), L mål afstand, K mål skala, B afgrænsning, N note, T navngiv rum, R gå rute, X slet målepunkt, H panorér, Esc afbryd, + og - zoom, 0 tilpas til skærm.
- **Zoom og panorering:** musehjulet zoomer der, hvor musen står. Panorér ved at holde mellemrumstasten nede og trække, med midterste museknap eller med hånd-værktøjet. På trackpad: knib for zoom, to fingre for at flytte. På tablet: knib med to fingre. Knappen med firkanten nederst til højre tilpasser tegningen til skærmen.
- **Beskeder** vises som korte bokse nederst på skærmen, og lange opgaver (import, scanning, vægsøgning, rapport) viser en "arbejder"-boks med spinner.
- **Tablet:** på berøringsskærme er knapper og felter mindst 44 px høje, og tastaturfokus er altid synligt.

- **Rumoversigt på tegningen:** har etagen en plantegning, vises rummene direkte på den, farvet efter målingen (god, middel, dårlig, ikke målt) med signal og hastighed, og Wi-Fi-punkterne er markeret. Til højre står alle rum i en liste. Tryk på et rum for at måle eller se detaljer. *+ Rum* og *Placér* lader dig trække en firkant der, hvor rummet ligger; Ctrl+Z fortryder. Etager uden plantegning vises stadig som kasser.

## Planlægning (nyt)

- **Målestok som første skridt:** efter import af en plantegning spørger programmet straks efter en kendt længde. Uden rigtig målestok bliver afstande og heatmap forkerte.
- **Find vægge automatisk** (tryllestaven i værktøjslinjen): tykke streger bliver ydervægge, tynde bliver indervægge, og huller i ydervæggen med streger på tværs bliver vinduer. Tomme huller er døre. Du vælger materiale for hver gruppe, ser resultatet før du bruger det, og kan fortryde med Ctrl+Z. Kun vandrette og lodrette vægge findes; det virker bedst på rene sort-hvide tegninger.
- **Nye materialer:** *Energiglas / termorude* (26 dB) og *Dør (træ)* (3 dB). Moderne termoruder har en metalbelægning, der typisk dæmper 20-40 dB, og er en af de største fejlkilder i parcelhuse. 26 dB er et midtergæt; mål efter.
- **6 GHz:** kan vælges for modeller, hvor databladets værdier er tjekket (U6 Enterprise, U7 Pro, U7 Pro Max, U7 Pro XGS, U7 Pro Wall). For andre modeller er 6 GHz gråt. Udbredelsen ved 6 GHz regnes lidt kortere og med lidt mere vægdæmpning end 5 GHz, og antennemønstret for 5 GHz genbruges.
- **Lag i Planlæg:** *Signal* (stærkeste signal), *Roaming* (grøn hvor mindst to punkter når kravet, så enheder kan skifte uden afbrud) og *Kanaler* (orange/rød hvor et andet punkt på samme kanal høres over -82 dBm). Kanalen sættes på hvert punkt eller hentes fra UniFi; punkter uden kanal kan ikke vurderes. På 2,4 GHz regnes kanaler under 5 fra hinanden som overlappende.
- **Hent fra UniFi (valgfrit):** under Wi-Fi-punkter. Indtast controllerens adresse og en API-nøgle (UniFi Network > Indstillinger > Integrations). Programmet henter access points, model, kanaler og antal klienter via UniFi's officielle API og ændrer intet på controlleren. Nye punkter lægges som "ikke placeret", og du sætter dem på tegningen. Kræver UniFi Network 9 eller nyere og at computeren er på kundens netværk. Nøglen gemmes kun i browseren, hvis du sætter hak, og kommer aldrig med i projektfilen. Sendestyrken tages fra databladet, fordi API'et ikke oplyser den. Funktionen er testet mod en efterlignet controller, ikke en rigtig.

## Hvad den kan og ikke kan

- Signal, kanal, bånd og link-hastighed aflæses for den computer, der kører programmet. Andre enheders signal kan ikke måles herfra, kun om de svarer.
- Routerens firmware kan ikke aflæses sikkert og vises derfor ikke.
- **macOS:** Apple skjuler Wi-Fi-navn og BSSID for programmer uden lokationstilladelse. Programmet virker alligevel, men kan ikke altid se hvilket punkt du er forbundet til. I Flyt-guiden kan du da sætte hak i *Jeg er forbundet til hovedpunktet*. Live-aflæsning på Mac tager 1-3 sekunder pr. opdatering.
- Hastighedstesten bruger Cloudflares test-server (`speed.cloudflare.com`). Producentnavne slås op i IEEE's offentlige liste, som hentes én gang og gemmes i `data/`.

## Sikkerhed og data

- Serveren lytter kun på 127.0.0.1 og afviser kald med fremmed Host/Origin.
- Programmet kører kun læsende kommandoer (`netsh`, `system_profiler`, `ping`, `arp`) og kortvarige forbindelsesforsøg til få usikre porte (21, 23, 3389, 5900) på enheder i dit eget netværk. Det ændrer ingen indstillinger og gætter ingen adgangskoder.
- Alt gemmes lokalt i `data/state.json`. Slet filen for at starte forfra.

## Filer

- `wifi_diagnose.py` server og API
- `probes.py` målinger og parsere (Mac, Windows, Linux)
- `diagnose.py` reglerne der finder årsagen
- `dashboard.html` brugerfladen
- `unifi.py` valgfri hentning af access points fra UniFi
- `version.py` versionsnummer (sættes automatisk ved udgivelse)
- `WifiSurvey.spec`, `.github/` bygning af exe og udgivelse (se GITHUB.md)
- `tests/test_all.py` enhedstest: `python3 tests/test_all.py`
