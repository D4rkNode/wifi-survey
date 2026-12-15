# Ændringslog (dansk)

Danske versionsnoter til vinduet "Nyt i Wi-Fi Survey". Samme versionsnumre og samme format som CHANGELOG.md. Mangler en version her, vises den engelske tekst.


## 1.30.0

- **Forklar signal.** I Planlægning vælger du det nye værktøj *Forklar* (tast F) og trykker et sted på kortet. Et panel viser signalet dér, hvilket Wi-Fi-punkt det kommer fra, og hvad der svækker det på vejen: vægge efter type, døre (åbne døre koster ingenting), møbler og etageadskillelser med hvor mange dB hver tager. Er stedet under kravet, får du den hurtigste forbedring: flyt det Wi-Fi-punkt til et bedre sted. Forslaget ser på hele etagen og ikke kun på det sted, du trykkede, og placerer aldrig Wi-Fi-punktet i et soveværelse, bad eller skur. Gange og fællesarealer foran flere værelser foretrækkes. Kortet viser det nye sted med en blå pil og prik, før du trykker *Flyt AP hertil*, og Ctrl+Z fortryder. Kun det ene Wi-Fi-punkt flyttes. Rådet er en forudsigelse fra tegningen, så mål efter flytningen.

## 1.29.0

- **Finjustér vægge efter dine målinger.** I Planlægning åbner du *Visning* og trykker *Finjustér vægge* (vises, når den valgte opmåling har mindst 12 punkter). Programmet sammenligner målingerne med modellen og finder, hvor meget hver vægtype i virkeligheden dæmper, fx mursten 12 dB i stedet for 8 dB. Du ser de gamle og nye værdier og den forventede fejl, før du accepterer, og fejlen er målt på punkter, der ikke blev brugt til beregningen, så den ikke bliver pænere end virkeligheden. Kun vægtyper, som målingerne faktisk går igennem, ændres, og værdierne holder sig tæt på standarden, når der er få data. Ét klik bruger værdierne, *Tilbage til standard* nulstiller, og Ctrl+Z fortryder. Heatmap, automatisk placering og væg-menuerne bruger de justerede værdier.

## 1.28.1

- Udearealer hæfter sig til kanten af grunden og til kanten af andre udearealer (ud over væggene), så græs, terrasse og indkørsel passer sammen uden hvide mellemrum.
- 3D aften og nat: loft- og gulvlamper kaster ikke længere stribede skygger fra deres eget lys.
- Nye billeder i README: udearealer, aften og nat i 3D og de nye ikoner for Wi-Fi-punkter.

## 1.28.0

- Skift mellem lyst og mørkt tema sker nu med en blød cirkel, der breder sig ud fra den knap, du trykkede på, i stedet for et hårdt skift. Indstillingen "reducer bevægelse" respekteres.
- Nyt temavalg: Følg systemet. Vælg Lyst, Mørkt eller Følg systemet under Indstillinger, Udseende. Med Følg systemet følger programmet din Windows- eller Mac-indstilling og skifter med den. Har du aldrig valgt et tema, følges systemet.

## 1.27.3

- 3D aften og nat: lyset fra lamper bliver nu i rummet og skinner ikke længere gennem væggene. Lamperne kaster rigtige skygger.
- Lyset kommer ud gennem vinduerne i rum med en tændt lampe: en blød lysplet på jorden udenfor, og ting lige uden for vinduet bliver oplyst.
- Om natten gløder kun vinduer i rum med en tændt lampe.

## 1.27.2

- Nye rum får det gulv, du sidst har valgt. Vælg Auto for at gå tilbage til automatisk gulv ud fra rummets navn.
- 3D aften og nat: lyset kommer nu kun fra de lamper, du selv har sat. Rum uden lamper er mørke, og en lampe i et rum er rummets eneste lys.
- Nyt møbel: Væglampe (facade). Den sætter sig fast på væggen og lyser facaden op i 3D om aftenen og natten. Facadelamper kommer ikke længere af sig selv.
- 3D-visningen åbner altid i dagslys.
- Teksten i 3D-værktøjslinjen er skarp igen.

## 1.27.1

- Musehjulet scroller nu i møbelbiblioteket (og andre lister i panelet), også når musen står over et kort.
- Biblioteket bevarer scroll-positionen, når du vælger eller placerer et møbel, i stedet for at hoppe til toppen.

## 1.27.0

- Man kan ændre møblers mål: skriv bredde og dybde direkte i bjælken over det valgte møbel.
- Flere senge: 120, 140, kingsize 180 og super king 200 cm samt køjeseng og tremmeseng.
- Nyt til badeværelset: walk-in bruser med glasvæg, dobbelt håndvask, håndklædetørrer og vaskesøjle.
- Ny gruppe *Have og terrasse*: havebord med stole, loungesæt, liggestol, grill, trampolin, krukke med plante, hegn, hæk, løvtræ, nåletræ, busk og buksbom som kegle eller kugle.
- Nyt værktøj *Udeareal*: træk en kasse op udenfor huset til en græsplæne, terrasse eller indkørsel, og vælg græsplæne, stribet græs, vild eng, jord og bede, sten, terrassebrædder, grus, beton eller fliser. Græsarealer får tusindvis af rigtige græsstrå i 3D. Udearealer er ikke rum og har ingen vægge, og de vises i 3D.
- Wi-Fi-dækning vises også på udearealer (græsplæne, terrasse osv.), hvor belægningen tones ned under heatmappet, så farverne står lige så tydeligt som indenfor. Hvert areal viser, hvor stor en del der har mindst -72 dBm, og husets tal er uændrede. I 3D får græsstråene signalets farve.
- Wi-Fi-punkter i 3D er rigtige access points under loftet (eller på væggen) med en lysring i rollens farve, en tynd linje ned til gulvet og et blødt mærke på gulvet, så man ser både hvor de hænger, og hvor de står i rummet.
- 3D-bjælken er ryddet op og står på én linje: lys og visning ligger i to små menuer, og bjælken tilpasser sig smalle vinduer.
- I 3D skjuler knappen *Lamper* spots i loftet og lamper på facaden, mens lyset bliver.
- Otte nye gulve: lyst egetræ, grå laminat, mørkt træ, sildeben, mørke fliser, tæppe, terrassebrædder og græs. Hvert rum viser nu små gulvprøver at vælge imellem.
- Ny plafond til loftet, der lyser hele rummet op ligesom loftlampen.
- 3D-visningen har lamper på facaden om aftenen og natten, valg mellem varmt og koldt lys, trapper i 3D og sorte vægtoppe i den klassiske tegnestil.

## 1.26.0

- 3D-visningen har tre lysindstillinger: *Dag*, *Aften* og *Nat*. Om aftenen og natten får huset spots i loftet i hvert rum, bløde lyskegler på gulvet, oplyste vinduer og lamper, der tænder.
- Man kan selv sætte spotlys i loftet. Et rum med egne spots eller en loftlampe bruger dem i stedet for de automatiske spots, og en loftlampe lyser hele rummet op.
- Nye møbler under *Lys og pynt*: spotlys, gulvlampe, bordlampe, loftlampe, rundt sidebord, rundt tæppe, spejl, radiator og stor plante, tegnet i 2D og bygget i 3D.

## 1.25.5

- Wi-Fi-punkter, navne og streger vokser mindre, når man zoomer ind (højst 1,6 gange), så et access point ikke ser alt for stort ud ved siden af møblerne.

## 1.25.4

- Wi-Fi-punkter på plantegningen ligner nu et access point i loftet set oppefra: en hvid skive med blød skygge og en lysring om midterknappen i rollens farve (hovedpunkt blå, kablet grøn, mesh orange). Det valgte punkt løftes lidt med en blødere skygge og en tæt blå glorie i stedet for en stiplet ring, og et punkt, man flytter, ser ens ud i stedet for at blive en mørk cirkel.
- Når man zoomer ind, vokser ikoner, navne og streger på kortet nu med tegningen (lidt langsommere end tegningen, op til 2,4 gange), så de ikke bliver små i forhold til rummene. Wi-Fi-punkter og rumnavne tegnes i deres eget lag i skærmens opløsning, så de er skarpe ved enhver zoom.

## 1.25.3

- *Start forfra* på plantegningen fjerner nu også de Wi-Fi-punkter, der er placeret på etagen. Målinger bliver, og alt kommer tilbage med fortryd.

## 1.25.2

- Møbler i den klassiske tegnestil tegnes nu som skarpe sorte streger, der også er tydelige, når man zoomer ind.
- *Start forfra* er nu en knap i den øverste bjælke på plantegningen, så man kan rydde tegningen på etagen uden at åbne rum-værktøjet. Møbler ryddes også, og det kan stadig fortrydes.
- Blå infobeskeder er lettere at læse i mørkt tema.
- I rumoversigten står rummets navn nu midt i rummet og flytter sig, hvis en dør eller trappe er i vejen.

## 1.25.1

- Dialogen *Tegn huset selv* er bredere, så skabelonernes tekst fylder færre linjer og forhåndsbillederne af tegnestilene er større, og den får ikke længere en vandret rullebjælke.

## 1.25.0

- **Klassisk tegnestil:** en tegning, du selv laver, kan nu vises som en sort/hvid arkitekttegning: sorte vægge, tynde vinduer, døre som buer, mål i sort og møbler som stregtegninger. Vælg *Farver* eller *Klassisk* med forhåndsbilleder, når du starter tegningen, og skift når som helst under *Visning* (fortryd virker). Wi-Fi-beregningen er den samme i begge stilarter, og heatmappet kan stadig vises ovenpå.
- **Vægge uden materiale endnu:** vælg *Ikke valgt endnu* for ydervægge eller indervægge, fx til en tilbygning, der stadig er på tegnebrættet. Væggene tegnes hule med stiplet midterlinje, regnes som en almindelig væg på 8 dB, og panelet fortæller, hvor mange vægge der mangler materiale.
- **Tegning som billede** følger den valgte stil, og rumnavne får en hvid kant og bliver mindre i små rum, så de kan læses oven på møbler.

## 1.24.2

- **Træk møbler fra biblioteket:** træk et møbel fra listen direkte ud på tegningen. Det virker stadig også at trykke på møblet og så på tegningen.
- **Tæpper beholder deres farver** oven på heatmappet ligesom de andre møbler, i 2D og 3D.
- **Mørkt tema:** møbelbiblioteket har ikke længere hvid baggrund.
- **Smal menu:** søgeknappen viser kun sit ikon, når sidemenuen er klappet sammen.

## 1.24.1

- **Møblerne beholder deres farver:** møbler tegnes nu oven på heatmappet i stedet for under det (tæpper ligger stadig under).
- **Vender sig selv mod væggen:** senge, sofaer, TV, skabe, køkken og hvidevarer vender ryggen mod den nærmeste væg og lægger sig helt op ad den, når de sættes ind eller trækkes tæt på. Virker også på indlæste plantegninger med lidt skæve vægge. Et møbel, du selv har drejet, beholder sin retning.
- **Drejehåndtag:** et valgt møbel har en rund pil over sig; træk i den for at dreje (fanger hver 15° og præcis 90°, hold Shift for frit). Vinklen vises, mens du drejer.
- **Højreklik på et møbel** giver drej, vend mod væg, kopiér og slet i stedet for rummets menu.
- **Tydeligere markør:** en hånd over møbler, en lukket hånd mens de flyttes og en drejepil på håndtaget i stedet for et kryds.
- Møblets værktøjslinje lægger sig på den modsatte side af drejehåndtaget, så håndtaget aldrig skjules, og den skjules i 3D.
- På Windows åbner programmet i Chrome, hvis den er installeret, ellers i Edge (de virker ens).

## 1.24.0

- **Møbler:** nyt værktøj *Møbler* (I) med ca. 35 ting i en varm, levende stil: senge, sofaer, lænestol, sofabord, tæppe, TV-bord, væghængt TV, TV på fod, reol, planter, brændeovn, spiseborde, køkkenrække og køkkenø, køleskab, komfur, opvaskemaskine, bad, vaskemaskine og tørretumbler, skrivebord, bil, cykel og mere. Søg i biblioteket, tryk på en ting og tryk på tegningen. R drejer, Shift sætter flere ind, og tingene lægger sig op ad væggen, når de trækkes. En lille værktøjslinje ved det valgte møbel drejer, kopierer eller sletter det.
- **Møbler, der dæmper Wi-Fi, regnes med:** køleskab (10 dB), bil (8 dB), ovn, brændeovn, metalreol, akvarium (6 dB), vaskemaskine, opvaskemaskine (4 dB) og TV (3 dB) indgår i heatmappet og i *Placér automatisk*. De har en stiplet kant, og tallet kan ændres pr. ting. Almindelige møbler ændrer ikke resultatet.
- **Ny 3D-visning:** 3D tegnes nu med Three.js, med rigtigt lys, bløde skygger og detaljerede møbler (senge med sengegavl, dyne og puder, sofaer med løse puder, borde med stole, køkken med overskabe, bil med hjul og lygter). Væggene er stadig lyse med skygge og materialets farve på toppen, og heatmap, Wi-Fi-punkter og navne virker som før. Alt ligger i programmet, så det virker uden internet. Computere uden WebGL får automatisk den hidtidige 3D-visning. Møbelmodellerne er tilpasset fra floorplan-3d (MIT).
- **Gulve:** rum, du tegner, får trægulv, fliser (bad, bryggers), beton (garage, udhus) eller sten (terrasse) ud fra navnet. Gulvet kan ændres pr. rum, og møbler og gulve kan skjules under *Visning*.
- Mens møbelværktøjet er valgt, tones heatmappet ned, så man kan se, hvad man flytter. Rettet: når en væg flyttes eller en dør åbnes, opdateres heatmappet nu altid.

## 1.23.0

- **Tydeligere døre:** en dør tegnes altid med dørblad og en fuldt optrukket bue, som på en plantegning; symbolet viser, hvor døren er, og hvilken vej den slår op, ikke om den står åben. Vælg mellem dør, dobbeltdør, skydedør og døråbning (et hul uden dør) i panelet for *Dør*.
- **Åben eller lukket af sig selv:** døre i ydervægge regnes som lukkede (3 dB), døre inde i huset som åbne (0 dB), og døråbninger dæmper aldrig signalet. Du kan ændre det på hver dør. Eksisterende døre regnes som før.
- **Tryk på en dør for at ændre den:** en lille værktøjslinje ved døren vender den, spejler hængslet, skifter mellem åben og lukket eller sletter den (væggen lukkes igen). Afstandene til væggens ender vises, døren kan trækkes langs væggen, og type og bredde ændres i panelet. Virker også på indlæste plantegninger.


## 1.22.0

- **Tegn huset selv:** et tredje valg på oversigten og ved siden af import af plantegning. Du får en tom tegning med gitter i meter, så der er intet skala-trin. Start tomt eller fra en skabelon (parcelhus, L-formet hus, rækkehus).
- **Rum som kasser (R):** træk et rum op fra hjørne til hjørne, eller peg og skriv målene (`4,5 x 3,2` + Enter). Rum, der rører hinanden, deler én væg, og vægge ud mod det fri bliver ydervægge af sig selv. Tryk på et rum for at ændre navn, bredde og dybde; rummet ved siden af følger med.
- **Vinduer (W) og trapper (S):** peg på en væg for at sætte et vindue på 0,6 til 3 m i, og træk en kasse op til en trappe. Vinduesværktøjet virker også på indlæste plantegninger.
- **Præcise væglængder:** skriv længden, mens du tegner en væg, og tryk Enter.
- **Tegnet som en plantegning:** vægge fyldt i materialets farve med mørk kant, vinduer som tynde dobbeltlinjer, døre med dørsving, rum med navn og areal, og mållinjer langs huset. Rummenes omrids bliver afgrænsningen, så heatmappet holdes inde i huset.
- **Glas og døre erstatter væggen:** et vindue, en glasvæg eller en dør tegnet med *Tegn væg* oven på en eksisterende væg erstatter nu det stykke af væggen i stedet for at ligge ovenpå. Vinduer tegnes lige så tykke som væggen, de sidder i.
- Højreklik eller Esc fortryder et rum, du er i gang med. En tegning lavet i programmet starter sporet *Planlæg ny opsætning*, så oversigten fortsætter derfra; du kan skifte på oversigten. Alt gemmes af sig selv.
- **Flyt flere vægge på én gang:** hold Shift nede i *Rediger væg*, og tryk på væggene for at vælge dem samlet, og træk så i en af dem. På en tegning lavet i programmet vælger ét klik hele væggen fra hjørne til hjørne med døre og vinduer. Væggene flyttes i én retning ad gangen (Alt for frit), følger gitteret, og vægge, der hænger fast i enderne, strækkes med. Rum følger med, når hele deres kant flyttes.
- **Døre og vinduer holder afstand til hjørner:** de holder en halv vægtykkelse plus 5 cm fra vægge, der støder til i enderne, så de ikke længere hakker i hjørnet.
- **Start forfra:** rydder rum, vægge, døre, vinduer og trapper på etagen (Wi-Fi-punkter og målinger bliver). Ctrl+Z fortryder.
- Korte stykker mellem valgte vægge (fx ved en T-samling) flyttes med, så der ikke efterlades en stump. En flytning, der ville efterlade gulv uden rum, afvises med en forklaring. Nye rum fastgøres til eksisterende vægge, så der ikke opstår smalle mellemrum mellem rummene.
- Flere bygninger hver for sig (fx hus og garage) ligger alle inden for afgrænsningen. *Rumoversigt* viser de tegnede vægge, og rapporten beskærer tegningen til huset.
- Et rum, der trækkes ud over kanten, stopper ved tegnefladens kant. Skrevne mål laver et nyt rum, hvor du peger; de ændrer kun det valgte rum, når du peger inde i det.
- *Wi-Fi-punkter* opretter ikke længere et tomt, ikke-placeret hovedpunkt, når værktøjet åbnes; det første tryk på kortet laver det.
- **Tegning som billede:** *Tegning* downloader en ren plantegning med mål som PNG.


## 1.21.7

- Betonvægge er nu lysegrå med en mørk kant i stedet for dyb rød, som så lilla ud og var let at forveksle med gips. Kanten gør dem synlige på både lyse og mørke tegninger.


## 1.21.6

- **Versionsnoterne er nu på dansk**, når programmet kører på dansk.
- Kursiv tekst i versionsnoterne vises nu som almindelig kursiv i linjen og ikke som en blå boks.


## 1.21.5

- **Vægge er lettere at se på mørke tegninger:** mens et vægværktøj er valgt, bliver plantegningen gjort lidt lysere, så de tegnede vægge skiller sig ud fra tegningens egne streger. Beton vises nu i en dyb rød i stedet for næsten sort, som forsvandt på tegninger med mørke vægge.
- *Find vægge automatisk* foreslår nu gasbeton (6 dB) til indervægge i stedet for beton, som passer til de fleste danske huse. Det kan stadig ændres, før det bruges.


## 1.21.4

- **Højreklik under tegning af vægge stopper kun væggen.** Det åbner ikke længere materialemenuen, når musen står over en anden væg. Materialet på en færdig væg skiftes med *Rediger væg* (E) og højreklik på væggen.


## 1.21.3

- Vinklen, der vises, når man tegner en væg med Shift, måles nu fra vandret (0°, 45° eller 90°), så begge diagonaler viser 45° i stedet for 45° og 135°.


## 1.21.2

- Standardbredden for døre er nu 0,7 m, som passer til dørene på de fleste husplaner. 0,6 m og 0,7 m er tilføjet til listen over bredder.


## 1.21.1

- **Døre kan vendes:** når du peger på en væg med Dør-værktøjet, flytter du musen til den ene side af væggen for at vælge, hvilken vej døren åbner, og mod den ene ende af åbningen for at vælge hængselssiden. Døren bliver stående, mens du gør det. Placerede døre viser deres dørsving på plantegningen.
- Dørsymbolet er lidt mindre, og standardbredden er nu 0,8 m.


## 1.21.0

- **Shift tegner lige linjer:** hold Shift nede for at låse en væg til vandret, lodret eller 45°, som i tegneprogrammer. Uden Shift bliver næsten lige linjer stadig rettet ud. Alt tegner helt frit. Den låste vinkel vises ved musen.
- **Tydeligere fastgørelse mellem vægge:** en væg fastgøres nu på en anden væg (T-samling) og ikke kun til dens hjørner, og den flugter vandret og lodret med andre vægges hjørner med en stiplet hjælpelinje. En lille markør viser, hvad den fastgøres til: cirkel for et hjørne, firkant for en væg, kryds for en hjælpelinje. Samme fastgørelse bruges, når man trækker i enden af en væg.
- **Nyt Dør-værktøj (O):** klik på en væg for at skære en åbning og indsætte en lukket dør (3 dB) eller lade den stå som åben døråbning. Bredde 0,8-1,8 m. En forhåndsvisning med dørsving følger musen. Uden skala får døren en omtrentlig bredde.
- Forhåndsvisningen af den væg, der tegnes, forsvinder ikke længere, når heatmappet tegnes om.


## 1.20.0

- **Væg- og vinduesgenkendelse målt mod rigtige optegninger:** indstillingerne i *Find vægge automatisk* er finjusteret mod 20 plantegninger, som en erfaren bruger har tegnet op i hånden. På det sæt steg den samlede score fra 0,59 (1.19.1) til 0,65.
- **Vinduer i arkitekttegninger:** hvor en ydervæg er tegnet med en ydre og en indre streg, undersøges båndet imellem dem. Skraveret eller udfyldt betyder væg; et tomt bånd med streger langs væggen betyder vindue.
- Streger på farvede flader (fliser, terrasser) bliver ikke længere taget for tynde vægge.


## 1.19.1

- **Døre:** en dørbue med dørblad markerer en åbning. Døre inde i huset forbliver åbne; en dør i en ydervæg får dørmaterialet. Dørkarme og åbninger tegnes ikke længere som glas eller mursten.
- **Tynde indervægge**, der er tegnet som to tynde parallelle streger (almindeligt på arkitekttegninger), bliver nu fundet. En enkelt streg, f.eks. en målelinje, er ikke en væg.
- Glas placeres kun i ydervægge. Glas inde i huset var næsten altid en dørkarm eller et skab.


## 1.19.0

- **Bedre genkendelse af vægge og vinduer:** vinduer, der fortsætter langs en ydervæg (lange glaspartier, vinduer ved siden af en dør), bliver fundet, og de mørke piller mellem ruderne bliver til væg i ydervæggens materiale. Skrå glasvægge og karnapper på ca. 45° bliver fundet. Yder- og indervægge skelnes nu efter placering (en væg ud mod det fri er en ydervæg) og ikke kun efter stregtykkelse. Vægge tegnet med to streger holdes som én væg, så dæmpningen ikke tælles to gange. Målelinjer, håndvaske, skabe og andre løse stumper bliver ikke længere til vægge. Døråbninger mellem indervægge forbliver åbne i stedet for at blive til vinduer.
- Rumfinderen bruger de nye vægge, så rum bag vinduer og glasvægge bliver fundet oftere.


## 1.18.0

- **Rumnavne læses fra tegningen:** *Find rum automatisk* læser nu teksten på plantegningen (Stue, Køkken/alrum, Værelse, Bad, Gang, Garage ...) og udfylder navnene. Hvert fundet navn bliver også sit eget rum, så rum, der før blev slået sammen, deles korrekt. Terrasse og overdækkede arealer er ikke markeret. Rum, der allerede findes, kan få deres navne med *Læs navnene på tegningen* i dialogen *Placér automatisk*. Alt kører lokalt i browseren med dansk sprogdata, der følger med programmet; intet sendes nogen steder hen. Det virker bedst på rene tegninger med vandret tekst; meget lille eller understreget tekst bliver måske ikke læst.


## 1.17.0

- **Placér automatisk tænker som en installatør:** den finder dørene mellem rummene og foretrækker gangen uden for dørene til flere rum, og i store stuer og køkkener et sted langs væggen mod soveværelserne. Soveværelser og kontorer får kun et punkt, når det ikke kan undgås; badeværelser, bryggers, garager, skure og carporte får aldrig et. Garager og skure tæller mindre i dækningsmålet. Efter placeringen flyttes hvert punkt lidt rundt lokalt, og et punkt fjernes, hvis de andre når målet uden det.
- **Terrasse gennem glasset:** en ny indstilling dækker også terrasse og have inden for afgrænsningen (med lavere vægt end indendørs) og foretrækker steder tæt på glasvægge og glasdøre.
- **Navngiv rummene først:** hvis de fleste rum stadig hedder "Rum 1", "Rum 2" ..., siger dialogen det og har en knap til at navngive dem. Rumnavne kommer nu med forslag (Stue, Gang, Soveværelse, Bad, Garage ...).
- **Væggenkendelse på arkitekttegninger:** vægge tegnet med to streger og skravering imellem bliver nu også fundet. Små billeder skaleres op ved import, så vægge, vinduer og rum kan findes.


## 1.16.0

- **Søg og gør alt (Ctrl+K):** én søgning efter rum, adgangspunkter, etager, projekter, sider og handlinger som *Placér automatisk*, *Ny opmåling* og *Lav PDF-rapport*. Findes også under *Søg* øverst i menuen.
- **Tastaturgenveje:** tryk **?** for at se dem alle.
- **Hvad er nyt:** efter en opdatering vises de vigtigste ændringer én gang. Klik på versionsnummeret nederst i menuen for at se alle versioner.
- **Forbindelse tabt:** hvis programmet stopper (konsolvinduet lukkes, eller computeren går i dvale), vises en besked, og siden forbinder igen af sig selv. Intet går tabt.
- **Enheder:** vælg flere enheder og placér dem i et rum eller tjek deres svartid på én gang. Tomme sider viser, hvad man skal gøre nu, og under indlæsning vises et skelet i stedet for "Indlæser ...".
- Trinene installationsplan og rapport på oversigten bliver grønne, når PDF- eller HTML-filen er lavet.
