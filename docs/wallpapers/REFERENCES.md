# Referencje scen assets-v1

Źródła opisów i wyboru kadrów. Przed generowaniem geometrii trzeba obejrzeć konkretną fotografię. Nie są dowodem gotowej warstwy.


---

# AA Launcher — kadry miast: północ i zachód

Kwerenda opisów i położenia obiektów w oficjalnych źródłach. Nie stanowi fotograficznej weryfikacji każdego detalu. Każda pozycja to propozycja pojedynczego, geograficznie spójnego kadru.

Grafiki docelowe mają być warstwowe: bazowa architektura bez wmalowanych księżyca, słońca, chmur, opadów, mgły, sezonowych liści ani rozbłysków lamp. Geometrię oświetlenia i roślinność przygotować osobno.

| Miasto | Kadr i cechy rozpoznawcze | Czego nie dodawać | Oficjalne źródło |
|---|---|---|---|
| Gdańsk | Żuraw widziany przez Motławę. Dwie masywne ceglane półokrągłe baszty, centralny drewniany mechanizm wysunięty ku wodzie. Rzeczywista pierzeja nabrzeża. | Neptuna nad wodą, sopockiego mola, hali stoczniowej zamiast Żurawia. | https://nmm.pl/zuraw/historia-zurawia/ |
| Gdynia | Dar Pomorza przy Nabrzeżu Pomorskim, z boku lub trzy czwarte. Biały kadłub, dokładnie trzy maszty, gęste olinowanie, zwinięte żagle. | Żurawia gdańskiego, rozwiniętych żagli podczas postoju, dodatkowych masztów. | https://nmm.pl/dar-pomorza/ |
| Szczecin | Centralna część Wałów Chrobrego od dolnej ulicy/nabrzeża ku górze: gmach Muzeum Narodowego nad tarasami, schody i balustrady, fontanna u stóp, dwie kolumny stylizowane na latarnie. | Zamku na osi schodów, gdańskich kamienic, morza zamiast Odry. | https://visitszczecin.eu/pl/kultura/80-waly-chrobrego |
| Bydgoszcz | Trzy spichrze przy Grodzkiej widziane przez Brdę: jasne ściany z ciemnym szkieletem szachulcowym, strome dachy. | Młynów Rothera na tym samym nabrzeżu, Opery Nova wciśniętej za spichrze. | https://www.visitbydgoszcz.pl/odkryj/trasy-zwiedzania/poznajemy-stare-miasto |
| Toruń | Ratusz Staromiejski z placu, ceglana gotycka bryła i masywna prostokątna wieża zegarowa. Wieża ma płaskie zwieńczenie, bez historycznego szpiczastego hełmu. | Wisły na rynku, Krzywej Wieży na rynku, wymyślonego wysokiego szpica. | https://visittorun.com/pl/content/ratusz-staromiejski |
| Olsztyn | Zamek Kapituły Warmińskiej od Łyny: gotyckie ceglane skrzydła, masywna okrągła wieża, mur od rzeki, strome dachy. | Wielkiego kompleksu malborskiego, drugiej bliźniaczej wieży, Wysokiej Bramy jako części zamku. | https://visit.olsztyn.eu/place/1047/zamek-kapituly-warminskiej |
| Sopot | Molo od wejścia ku morzu albo boczny kadr od plaży. Drewniany pomost, jasne balustrady, lampy, morze po bokach. | Grand Hotelu lub latarni na końcu mola, klifów Orłowa, drzew na pomoście. | https://kartaturysty.visit.sopot.pl/pl/partnerzy/molo-w-sopocie-1797369 |
| Elbląg | Brama Targowa od południa, z ulicy Stary Rynek: pojedyncza prostokątna ceglana wieża, ostrołukowy przejazd i wysoka nisza, pary małych okien, zegar, dach czterospadowy z lukarnami. | Bramy dwubasztowej, zamku, katedry wyrastającej z bramy. | https://zabytek.pl/pl/obiekty/elblag-brama-targowa |
| Koszalin | Katedra Niepokalanego Poczęcia NMP, ujęcie trzy czwarte z placu: gotycka ceglana bazylika, wydłużone prezbiterium, jedna masywna kwadratowa wieża. | Dwóch smukłych wież Żyrardowa, wymyślonego gotyckiego ratusza. | https://koszalin.pl/pl/page/staromiejska-trasa-turystyczna-0/page/0/4 |
| Słupsk | Ratusz od placu Zwycięstwa: rozbudowana neogotycka ceglana bryła z jedną dominującą wysoką wieżą zegarową; skwer na obrzeżach. | Portu Ustki przed ratuszem, zamku jako przybudówki, drugiej symetrycznej wielkiej wieży. | https://www.slupsk.pl/turysta/warto-zobaczyc/wieza-ratuszowa ; https://www.slupsk.pl/turysta/trasy-turystyczne/spacer-po-slupsku |
| Gorzów Wielkopolski | Katedra od Starego Rynku: gotycki ceglany kościół z masywną wieżą, wysoki dwuspadowy dach nad korpusem. | Bliźniaczych gotyckich iglic, pałacu, Warty na placu. | https://um.gorzow.pl/zabytki.html |
| Zielona Góra | Ratusz ze Starego Rynku: tynkowana bryła, czerwone dachówki, klasycystyczna fasada z trójkątnym przyczółkiem. Wieża na części północno-wschodniej, czworoboczna przechodząca w oktogon, hełm z trzema latarniami. | Palmiarni jako skrzydła, winnicy na rynku, wieży pośrodku symetrycznej fasady. | https://zabytek.pl/pl/obiekty/zielona-gora-ratusz |

## Uwagi do warstw — projekt i kontrola jakości

1. Wszystkie warstwy muszą mieć identyczny rozmiar płótna, punkt kadrowania i perspektywę. Jeden master geometrii; niezależne generowanie każdego wariantu zwykle rozsuwa okna, dachy i gałęzie.
2. Tło nieba pozostaje osobne i pełne; architektura ma prawdziwą alfę. Dym, chmury, słońce i księżyc nie mogą zostać wmalowane w bazę. Unikać jasnych obwódek na krawędziach dachu i koron.
3. Oddzielić materiał architektury od masek emisji: okna, latarnie i iluminacja elewacji w osobnych maskach. Poświata i odbicie na gruncie/wodzie to kolejne warstwy, bo samo rozjaśnienie okna nie oświetla otoczenia.
4. Pnie i główne gałęzie pozostają stałe. Korony i liście to sezonowe warianty dopasowane do tych samych gałęzi. Zimowa korona nie może zawierać jesiennych liści ukrytych pod śniegiem.
5. Rozdzielić powierzchnie: grunt utwardzony, ziemia/trawa, woda, dachy i roślinność. Osobne maski akumulacji śniegu zapobiegają równomiernemu zasypaniu pionowych ścian, rzek i całej jezdni.
6. Chmury potrzebują warstwy za obiektami; mgła także warstwy przed nimi i maski głębi. Bez głębi mgła jest tylko jednolitą szarą zasłoną, która niszczy czytelność.
7. Deszcz, grad i padający śnieg potrzebują płynnych pętli i rozróżnienia bliskich oraz dalekich cząstek. Krople nie mogą poruszać się jak płatki; grad powinien różnić się kształtem i ruchem. Zachować małą intensywność dla pulpitu samochodu.
8. Słońce i księżyc jako osobne elementy z maską horyzontu/architektury. Nie włączać drugiego źródła światła do tekstur. Światło dzienne i nocne wymagają spójnej korekcji całego kadru, bez magicznego świecenia północnej ściany.
9. Mokry grunt, śnieg zalegający i bieżący opad to odrębne stany. Brak opadu nie oznacza suchego chodnika ani natychmiastowego zniknięcia śniegu. Nie malować odbić światła na stałe do suchej bazy.
10. Pakiet: bezstratne RGBA PNG dla warstw i masek, wspólny manifest z identyfikatorem sceny, rozmiarem płótna, kolejnością warstw, sezonami, maskami i nazwami plików. Sprawdzić kompozycję na jasnym i ciemnym tle oraz po docelowym skalowaniu; animowane efekty powinny być osobnymi zasobami/pętlami, nie GIF-em całego krajobrazu.


---

# Kadry miast południa — materiał referencyjny do warstw tapet

Kwerenda: 2026-11-22. Zakres: 13 miast. Poniższe wybory kadrów są propozycjami kompozycji; źródła potwierdzają obiekt i jego cechy architektoniczne. Nie przeprowadzono porównania gotowych ilustracji ze zdjęciami, ponieważ ilustracje nie były tu generowane.

## Wspólne wymagania po korekcie użytkownika

- Architektura jako odrębna warstwa, bez nieba, księżyca, pogody, opadów, jesiennych liści ani zasłaniającej roślinności.
- Okna i oprawy lamp mogą należeć do warstwy bryły; emisja światła, poświaty i iluminacja osobno.
- Roślinność osobno; nie dorabiać drzew na historycznych placach tylko po to, aby obraz był jesienny.
- Jedna rzeczywista lokalizacja w jednym kadrze. Nie tworzyć sylwety miasta przez zestawienie odległych atrakcji.
- Otwory i prześwity (arkady, kratownice) powinny zachować przezroczystość tam, gdzie w rzeczywistości prześwituje tło. Nie utożsamiać ciemnego okna z przezroczystym otworem.

## Katalog

| Miasto | Proponowany pojedynczy kadr | Cechy bryły do zachowania | Nie dodawać / typowa pułapka | Źródło |
|---|---|---|---|---|
| Kraków | Sukiennice, szeroki widok długiej elewacji z płyty Rynku | Długa hala; renesansowa dekoracyjna attyka z grzebieniem i maszkaronami; ostrołukowe arkadowe podcienia | Nie przenosić Wawelu za Sukiennice. Nie zmieniać hali w katedrę z wieżami | https://www.krakow.pl/instcbi/1218%2Cinst%2C10966%2C783%2Cinstcbi.html |
| Wrocław | Stary Ratusz, kadr od narożnika południowo-wschodniego | Żółty ozdobny szczyt wschodni z tarczą zegara; rdzawoczerwona ściana południowa; gotycki detal, stromy dach, wieża w dalszej części bryły | Bez Ostrowa Tumskiego i mostów w tej samej pierzei. Nie mylić z Nowym Ratuszem | https://www.wroclaw.pl/dla-mieszkanca/rynek-wroclaw-wystawa-wroclawskie-metamorfozy |
| Katowice | Spodek, niska szeroka perspektywa z placu | Okrągła bryła ściętego stożka przypominająca przechylony latający talerz; srebrne aluminiowe łuski; masywna hala oparta na ziemi | Nie robić UFO unoszącego się w powietrzu. Nie wstawiać zabudowy Nikiszowca obok | https://www.spodekkatowice.pl/pl/fakty-i-liczby/49/ |
| Rzeszów | Ratusz od strony rynku | Zwarta trzykondygnacyjna wolnostojąca bryła; neogotyckie wieżyczki, neorenesansowy podcień, dekoracyjne neomanierystyczne szczyty | Nie dodawać Zamku Lubomirskich za ratuszem. Nie zastępować obiektu prostym renesansowym ratuszem | https://erzeszow.pl/1073-zabytki-rzeszowa/23108-obiekty-uzytecznosci-publicznej/23109-ratusz.html |
| Opole | Ratusz z płyty rynku | Włoska forma inspirowana Palazzo Vecchio; masywna wysoka czworoboczna wieża z zegarem i blankowaniem; podłużny korpus | Nie pomylić z cylindryczną Wieżą Piastowską i nie dostawiać jej do rynku | https://www.opole.pl/dla-turysty/atrakcja/rynek-ratusz |
| Kielce | Dawny Pałac Biskupów Krakowskich od frontowego dziedzińca | Symetryczny piętrowy korpus; centralna trójarkadowa loggia; dwa wysokie równoległe dachy; dwie widoczne frontowe wieże z ażurowymi hełmami i łącznikami | Pałac ma cztery wieże, ale nie ustawiać wszystkich czterech w jednym szeregu frontowym. Bez sztucznie dostawionej Karczówki | https://zabytek.pl/pl/obiekty/kielce-palac-biskupow-krakowskich-ob-muzeum-narodowe |
| Częstochowa | Jasna Góra, zewnętrzna panorama zespołu od strony placu pod szczytem | Jedna dominująca wysoka wieża sanktuarium; niższe zabudowania klasztorne i mury obronne | Nie tworzyć symetrycznej fasady z dwiema wieżami. Nie doklejać ratusza z pl. Biegańskiego | https://www.czestochowa.pl/jasna-gora ; https://arch.czestochowa.pl/page/1000%2Cjasna-gora-.html |
| Bielsko-Biała | Ratusz od placu Ratuszowego | Wydłużona neorenesansowa bryła z ozdobnymi ryzalitami; niesymetrycznie ustawiona dominanta wieży; wieża prostokątna z arkadową galerią i narożnymi wykuszami | Bez Zamku Sułkowskich połączonego z ratuszem; nie wyrównywać wieży do środka fasady | https://zabytek.pl/pl/obiekty/bielsko-biala-ratusz |
| Gliwice | Radiostacja, cała wieża z poziomu terenu | Smukła wysoka drewniana kratownica z modrzewia, szeroka podstawa, mocno zwężający się szczyt; widoczne prześwity pomiędzy belkami | Nie zastępować jej stalową wieżą Eiffla ani pełnym murowanym masztem. Bez ratusza pod wieżą | https://gliwice.eu/wizytowka/ciekawe-miejsca-zabytki-muzea/radiostacja?language=pl |
| Zabrze | Wieża ciśnień przy ul. Zamoyskiego 2, ujęcie całej bryły | Ośmioboczny układ ośmiu masywnych filarów i trzon centralny; duża czasza pod mansardowym dachem z latarnią; niskie kondygnacje użytkowe w podstawie | Nie mylić z inną zabrzańską wieżą kominowo-ciśnieniową przy ul. 3 Maja (ta ma mur pruski). Nie wstawiać szybu Guido tuż obok | https://miastozabrze.pl/2024/07/18/odwiedz-wystawe-carboneum-w-zabrzanskiej-wiezy-cisnien-4/ |
| Legnica | Kramy śledziowe, szeroki widok rzeczywistego szeregu przy Rynku | Osiem wąskich kamieniczek w południowej części bloku śródrynkowego, różne szczyty i dekoracje; realny rytm niewielkich fasad | Bez Zamku Piastowskiego jako sąsiedniego domu. Nie tworzyć przypadkowej gdańskiej pierzei | https://zabytek.pl/pl/obiekty/legnica-kamieniczka-221990 |
| Tarnów | Ratusz, kadr z płyty rynku | Niewielki prostokątny ceglany korpus; wysoka nietynkowana attyka z blendami i maszkaronami; wieża kwadratowa do attyki, wyżej okrągła z gankiem straży i ostrym dachem | Nie robić wielkiej fasady Sukiennic. Nie ustawiać wieży pośrodku przedniej ściany | https://tarnow.pl/Turystyka-i-sport/Zapraszamy-do-Tarnowa/Wybrane-tarnowskie-zabytki/Obiekty-zabytkowe-w-Starym-Miescie/Ratusz |
| Wałbrzych | Zamek Książ, zewnętrzny widok całego zamku z przeciwległego zbocza | Złożona bryła zamkowo-pałacowa na skalnym cyplu, wielokondygnacyjne skrzydła, dominująca wieża i mniejsze baszty; podstawa oraz tarasy wymagają osobnej warstwy terenu | Nie łączyć zamku ze Starą Kopalnią lub Palmiarnią w jednym bliskim kadrze. Las osobno, a nie wtapiany w mury | https://www.ksiaz.walbrzych.pl/turystyka/zamek ; https://zamki.pwr.edu.pl/zamek-ksiaz-w-walbrzychu/ |

## Uwagi do generowania warstw

Powyższa lista służy wyborowi obiektów, nie jest dokumentacją konserwatorską. Przy warstwach o dużej rozdzielczości należy obejrzeć zdjęcie źródłowe konkretnej fasady, zwłaszcza dla ratuszy Rzeszowa i Bielska-Białej oraz nieregularnej bryły Książa. Stała perspektywa i kadrowanie muszą być wspólne dla architektury, terenu i warstwy świateł. Efekty oświetlenia nie powinny być wmalowane w neutralną bazę.


---

# Kadry do warstwowej biblioteki AA Launcher — centrum i regiony

Research do projektu; 22 listopada 2026. To katalog kadrów i wskazówek do generowania, a nie gotowe obrazy. Wybrane źródła to miasta, regionalne organizacje turystyczne, parki narodowe i NID. Szczegóły kompozycji są propozycją projektową, nie pomiarem geodezyjnym.

## Zasada warstw

- Warstwa architektury/terenu: rzeczywista sylweta, neutralne rozproszone oświetlenie, przezroczyste niebo, bez księżyca, chmur, śniegu, deszczu, liści jesiennych i zapalonych lamp.
- Roślinność, sezonowe kolory, światła okien i latarni, niebo, księżyc oraz efekty wody/pogody powinny mieć osobne warstwy. Tło górskie oddzielić od najbliższego lasu.
- W bazach nie zastępować nieba szachownicą wmalowaną w obraz; potrzebny rzeczywisty kanał alpha. Nie osadzać napisu nazwy miasta w grafice.
- Krajobraz po wyłączeniu roślinności może wyglądać pustawo; to prawidłowy stan roboczy warstwy, nie finalny podgląd.

## Miasta — 8

| Miasto | Jeden rzeczywisty kadr i istotne cechy | Co wydzielić / czego nie mieszać | Źródło |
|---|---|---|---|
| Warszawa | PKiN z północnej strony, z alejek Parku Świętokrzyskiego. Jasna monumentalna stopniowana bryła, centralna wieża zegarowa, iglica. | Drzewa i latarnie parku osobno. Bez Starówki, Wisły i przypadkowych wieżowców przenoszonych do tego kadru. | [PKiN](https://go2warsaw.pl/palac-kultury-i-nauki/), [ZDM: park po północnej stronie PKiN](https://zdm.waw.pl/aktualnosci/swietlna-inwestycja-w-parku-swietokrzyskim/) |
| Poznań | Ratusz ze wschodniego frontu: renesansowa jasna fasada, trzykondygnacyjna arkadowa loggia, attyka, wysoka wieża zegarowa z ciemnym hełmem. | Bez katedry i zamku wstawionych przy ratuszu. Koziołków nie trzeba pokazywać na zewnątrz o każdej porze doby. | [Visit Poznań](https://visitpoznan.pl/ratusz-muzeum-poznania), [Poznań Film Commission — zdjęcia obiektu](https://poznanfilmcommission.pl/lokacja/ratusz/) |
| Łódź | Dziedziniec/rynek Manufaktury, długie przemysłowe elewacje z czerwonej cegły i powtarzalnym rytmem wysokich okien. Jeden ujednolicony kadr fabryczny. | Bez Piotrkowskiej, Księżego Młyna, pałacu Herbsta i łącznika z Hiellego. Światła okien oddzielnie. | [Turystyczny Portal Łodzi](https://lodz.travel/turystyka/co-zobaczyc/manufaktura/), [oficjalna Manufaktura](https://en.manufaktura.com/site/479/powstanie-manufaktury/rewitaliza-) |
| Lublin | Brama Krakowska oglądana od pl. Łokietka: ceglana masywna część dolna, tynkowana ośmioboczna nadbudowa z zegarem, barokowy hełm, niższe przedbramie. | Nie dokładać Zamku Lubelskiego tuż za bramą. Nie robić z niej wieży gotyckiej ze strzelistą iglicą. | [NID: Brama Krakowska](https://zabytek.pl/pl/obiekty/g-260576) |
| Białystok | Pałac Branickich od francuskiego ogrodu: jasna symetryczna szeroka fasada, centralny ryzalit, czerwone dachy, regularny układ parterów. | Partery, drzewa i światła osobno. Bez katedry przestawionej obok pałacu. | [Polski Wersal — szlak miejski](https://szlaki.bialystok.pl/polski-wersal/), [NID: ogród i zespół](https://zabytek.pl/pl/obiekty/bialystok-zespol-palacowo-parkowy-branickich) |
| Radom | Dawny ratusz, Rynek 1, w północno-wschodniej pierzei. Jasne neorenesansowe skrzydła, wysoka narożna kwadratowa wieża zegarowa, boniowanie, arkadowe okna i blankowane zwieńczenia. | Nie stawiać ratusza samotnie pośrodku placu; tam stał wcześniejszy rozebrany budynek. Bez katedry w tle wymyślonym na potrzeby kadru. | [CIT Radom — dawny ratusz](https://cit.radom.pl/kategoria-184-dawny_ratusz_rynek_1.html) |
| Kalisz | Ratusz na Głównym Rynku: jasny symetryczny korpus, wysoka centralna wieża zegarowa z ciemnym hełmem, spokojny plac wokół. | Bez sklejonej z ratuszem katedry. Nie pomylić z ratuszem poznańskim; brak jego trzech loggii. | [Miasto Kalisz — ratusz](https://www.kalisz.pl/dla-turysty/zabytki/ratusz%2C3) |
| Płock | Wzgórze Tumskie znad Wisły: skarpa z katedrą i opactwem na górze, szeroka rzeka u dołu; kadr obejmujący rzeczywisty jeden zespół. | Roślinność skarpy i odbicia osobno. Nie przenosić ratusza na Wzgórze Tumskie. | [Płocka Lokalna Organizacja Turystyczna — przewodnik 2026](https://turystykaplock.eu/wp-content/uploads/2026/01/19474-2025-PLOT-przewodnik-2026.pdf), [katedra](https://www.katedraplock.pl/) |

## Regiony — 14

| Region | Proponowany spójny kadr i cechy | Podział warstw / zakazane połączenia | Źródło |
|---|---|---|---|
| Tatry | Morskie Oko z północnego brzegu w stronę Mięguszowieckich Szczytów; skaliste granitowe ściany, jezioro w niecce, Mnich po prawej stronie panoramy. | Skały, woda i las osobno. Bez Giewontu i Zakopanego za Morskim Okiem. Bez liściastych pomarańczowych lasów na wysokich skalnych ścianach. | [Oficjalne Zakopane — Morskie Oko](https://www.zakopane.pl/strefa-turystyczna/turystyka/wycieczki-gorskie-zima/szlaki-zima/morskie-oko/) |
| Beskidy | Masyw Babiej Góry: rozciągnięty szeroki grzbiet, łagodne wznoszenie i opadanie, piętra lasu, kosodrzewiny i kamienistego szczytu. | Osobne pasma lasu i zarośli. Nie zastępować Babiej Góry tatrzańską zębatą ścianą. | [BgPN — o parku](https://www.bpn.babia-gora.pl/o-parku/), [flora](https://www.bpn.babia-gora.pl/flora/) |
| Bieszczady | Połonina Caryńska: otwarte trawiaste, falujące grzbiety nad lasem bukowym, dalekie miękkie pasma. | Trawy, buki i kamieniste podłoże jako osobne warstwy. Bez ostrych alpejskich turni i jeziora pod granią. | [BdPN — ścieżka Połonina Caryńska](https://archiwum.bdpn.pl/index.php?Itemid=149&category_id=2&flypage=shop.flypage&manufacturer_id=0&option=com_virtuemart&page=shop.product_details&product_id=23&vmcchk=1) |
| Karkonosze / Sudety | Śnieżne Kotły: rzeczywiste dwa polodowcowe kotły, skaliste ściany i grzęda dzieląca, łagodniejszy wierzch głównego grzbietu. | Skały bez śniegu w bazie; oddzielny śnieg, roślinność dna i niebo. Nie dokładać Śnieżki bezpośrednio nad kotłami. | [Karkonoski Park Narodowy — Śnieżne Kotły](https://kpnmab.pl/sniezne-kotly-pl/a) |
| Bałtyk | Piaszczysta plaża przy słowińskich wydmach: łagodny szeroki wał jasnego piasku, niski morski horyzont, pusty brzeg. | Wydmy, morze, linia piany i trawy osobno. Bez palm, gór i jednoczesnego kolażu kilku latarni. | [PROT — szlaki Słowińskiego PN](https://pomorskie.travel/punkty-poi/slowinski-park-narodowy-szlaki-turystyczne/) |
| Mazury | Śniardwy z brzegu/okolic Łuknajna: szeroka płaska tafla jeziora, niski odległy horyzont, trzcinowiska i kępy drzew. | Woda, trzciny, drzewa, odbicia osobno. Bez stromych fiordów i szczytów górskich. | [Mazury Travel — Śniardwy](https://mazury.travel/jezioro/sniardwy/), [MPK — punkt Łuknajno](https://mpk.warmia.mazury.pl/wieza-widokowa-nad-jeziorem-sniardwy/) |
| Kaszuby | Jezioro Ostrzyckie z Jastrzębiej Góry: rozgałęziona tafla, wyraźnie pagórkowate brzegi, pola i lasy w dalszym planie. | Woda, pola i drzewa osobno. Wiatrak w Ręboszewie jest innym miejscem — nie doklejać go bezpośrednio do kadru znad Ostrzyc. | [PROT — Góra Jastrzębia w Ostrzycach](https://pomorskie.travel/punkty-poi/gora-jastrzebia-w-ostrzycach/) |
| Jura Krakowsko-Częstochowska | Zamek Ogrodzieniec w Podzamczu: jasne wapienne ruiny powiązane z naturalnymi ostańcami, niepełne ściany i wieże. | Ruiny i skały baza, trawy/drzewa osobno. Bez kompletnego baśniowego zamku, bez dołączania Maczugi Herkulesa z Pieskowej Skały. | [Śląska Organizacja Turystyczna — Ogrodzieniec](https://slaskie.travel/touristinformation/118073) |
| Puszcza Białowieska | Wnętrze starego lasu liściastego i mieszanego: potężne pnie, zróżnicowane drzewostany, powalone rozkładające się drewno. | Pnie i martwe drewno można oddzielić od koron i runa. Nie dodawać gór. Żubr opcjonalny osobny asset; nie jest konieczny do rozpoznawalności lasu. | [Białowieski Park Narodowy](https://bpn.com.pl/index.php?Itemid=178&lang=pl), [dawny rezerwat ścisły](https://bpn.com.pl/index.php?Itemid=205&id=1600&lang=pl&option=com_content&task=view) |
| Roztocze | Stawy Echo pod Zwierzyńcem: płaska dolina, płytkie zbiorniki, piaszczysta wydma i drewniane pomosty, otaczający las. | Woda osobno — źródło podaje sezonowe spuszczanie na przełomie października/listopada. Nie dodawać kościoła na wodzie ze Zwierzyńca na Stawach Echo. | [Roztoczański PN — Stawy Echo](https://rpn.gov.pl/stawy-echo), [opis historyczny i sezonowa woda](https://roztoczanskipn.pl/pl/turystyka/atrakcje/stawy-echo) |
| Pojezierze Pomorskie | Jezioro Drawsko z punktu Warniłęg–Uraz: urozmaicona linia brzegowa, zatoki, półwyspy i łagodne polodowcowe wzniesienia. | Teren, woda, las osobno. Bez udawania otwartego morza i bez górskiej scenerii. | [Pomorze Zachodnie — jeziora i punkt widokowy](https://pomorzezachodnie.travel/zaplanuj-pobyt/aktywnie-jeziora-rower-i-kajak/) |
| Żuławy | Wiatrak w Palczewie i płaski krajobraz pól: murowano-drewniany holender, niewysokie otoczenie, szeroki niski horyzont. | Wiatrak, teren, drzewa/trawy osobno; skrzydła można wydzielić. Bez wzgórz i bez zmiany wiatraka w kaszubski koźlak. | [PROT — Palczewo](https://pomorskie.travel/artykuly/palczewo-zulawska-wies/) |
| Dolina Wisły | Naturalny roztokowy odcinek środkowej Wisły: szerokie płytkie ramiona rzeki, piaszczyste łachy i wyspy, niskie zarośla łęgowe. | Woda, piasek i roślinność osobno. Bez fikcyjnego miasta jako dominanty; bez alpejskiego wąwozu. | [Konstancin-Jeziorna — Dolina Środkowej Wisły](https://www.konstancinjeziorna.pl/news/rezerwaty-przyrody/dolina-srodkowej-wisly) |
| Mazowsze | Tradycyjny krajobraz na obrzeżach Kampinosu: płaska mozaika pól i pastwisk, polna droga, charakterystyczne głowiaste wierzby. | Pole i droga baza; pnie wierzb, korony/liście osobno. Bez tatrzańskich szczytów i bez dworku wstawionego przypadkowo na polu. | [Samorząd Mazowsza — krajobraz kampinoski](https://mazovia.pl/pl/ekologia/aktualnosci/65-lat-kampinosu.html) |

## Uwagi dla tworzenia assetów

Powyższe źródła sprawdzają tożsamość obiektu i sens geograficzny kadru. Ścisłe dopasowanie proporcji fasad wymaga jeszcze konkretnego zdjęcia referencyjnego oglądanego podczas generowania. Nie należy przedstawiać samego opisu tekstowego jako fotograficznego odwzorowania. Każde źródło jest wykorzystane w krótkiej parafrazie.



### Hiellego — supplementary photo evidence, 2026-11-25

[Inventory comparison](audit/2026-11-25/p0-hiellego-independent-inventory.json): three supplementary photographs, reverse and entrance views; no change of selected canonical Onet frame or accepted REF artifacts.


---

# Sceny lokalne przy Żyrardowie (30.11.2026)

Zdjęcia obejrzane (miniatury 900 px); bajty zdjęć nie są kopiowane do repozytorium. Szczegóły kadru, inwentarz i zakazy: reference.json każdej sceny.

| Scena | Główne źródło | Autor, data, licencja | Dodatkowe |
|---|---|---|---|
| wiskitki-kosciol | https://commons.wikimedia.org/wiki/File:2013_All_Saints_church_in_Wiskitki_-_01.jpg | Jolanta Dyr, 2013-06-02, CC BY-SA 3.0 | MOs810 2021 (CC BY-SA 4.0), Przemysław Jahr 2012 (PD) |
| mszczonow-kosciol | https://commons.wikimedia.org/wiki/File:Ko%C5%9Bci%C3%B3%C5%82_%C5%9Bw_Jana_Chrzciciela_w_Mszczonowie.jpg | Przemysław Jahr, 2013-02-15, domena publiczna | Sylwia Botev 2022 (CC BY 3.0 PL) |
| grodzisk-mazowiecki-kosciol | https://commons.wikimedia.org/wiki/File:Grodzisk_Maz.,_Ko%C5%9Bci%C3%B3%C5%82_p.w._%C5%9Awi%C4%99tej_Anny_03.jpg | Andrzej Błaszczak, 2021-05-13, CC BY-SA 4.0 | to samo 01 (CC BY-SA 4.0), Jan Stradowski 2007 (CC BY 3.0) |
| skierniewice-palac-prymasowski | https://commons.wikimedia.org/wiki/File:Skierniewice_palac_prymasowski.jpg | Piotr Kożurno, 2012-05-03, CC BY-SA 3.0 | Pko 2012 (CC BY-SA 4.0), Piotr Cyniak 2015 nocą (CC BY-SA 4.0) |

### Wiskitki — supplementary planting reference (2026-12-20)

- [Frontal aerial, 17.08.2022](https://commons.wikimedia.org/wiki/File:Ko%C5%9Bci%C3%B3%C5%82_i_Plac_Wiskitki.jpg) and [side/rear aerial, same date](https://commons.wikimedia.org/wiki/File:Ko%C5%9Bci%C3%B3%C5%82_w_Wiskitkach.jpg), SylwiaP84, CC BY-SA 4.0: visually inspected, group-level constraints only. No photograph pixels copied. Keep pinned camera and REF status unchanged; [report](audit/2026-12-20/wiskitki-aerial-planting-reference-gate.json).

### Mszczonów — materiał drzew (2026-12-22)

- [2021 Elv.,neue Kaiserlinde am 28.01.21-3.jpg](https://commons.wikimedia.org/wiki/File:2021_Elv.,neue_Kaiserlinde_am_28.01.21-3.jpg), Horst Bechtel, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/): piksele użyte po przeróbce w `mszczonow-kosciol/trunks_back.png`. Warstwa i jej przeróbki pozostają na CC BY-SA 4.0; aplikacja musi podać autora, licencję i fakt zmian. [Raport](audit/2026-12-22/mszczonow-light-v1-trunks-v1.json).

### Wiskitki — materiał drzew (2026-12-22)

- [Jesion wyniosły w Bobrownikach Śląskich.jpg](https://commons.wikimedia.org/wiki/File:Jesion_wynios%C5%82y_w_Bobrownikach_%C5%9Al%C4%85skich.jpg), PanRedaktor, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/): piksele użyte po przeróbce w `wiskitki-kosciol/trunks_front.png`. `trunks_back.png` używa lipy Horsta Bechtela opisanej przy Mszczonowie. Obie warstwy pozostają na CC BY-SA 4.0; aplikacja musi podać autorów, licencję i fakt zmian. [Raport](audit/2026-12-22/wiskitki-trunks-v1.json).

### Grodzisk Mazowiecki i Skierniewice — materiał drzew (2026-12-22)

- Lipa Horsta Bechtela i jesion użytkownika PanRedaktor, opisane wyżej przy Mszczonowie i Wiskitkach, oba [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/): piksele użyte po przeróbce w `grodzisk-mazowiecki-kosciol/trunks_back.png` (tylko lipa), `grodzisk-mazowiecki-kosciol/trunks_front.png` i `skierniewice-palac-prymasowski/trunks_back.png`. Warstwy pozostają na CC BY-SA 4.0; aplikacja musi podać autorów, licencję i fakt zmian. [Raport](audit/2026-12-22/grodzisk-skierniewice-trunks-v1.json).

### Grodzisk Mazowiecki — materiał koron (2026-12-22)

- [Tilia cordata, Lipa2009.jpg](https://commons.wikimedia.org/wiki/File:Tilia_cordata,_Lipa2009.jpg), ImreKiss, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/): piksele użyte po przeróbce w `crowns_spring_*`, `crowns_summer_*` i `crowns_autumn_*` Grodziska. Zasięg gałązek pochodzi z warstw pni (Horst Bechtel, PanRedaktor, CC BY-SA 4.0), dlatego warstwy koron są na CC BY-SA 4.0; aplikacja musi podać wszystkich autorów, licencje i fakt zmian. [Raport](audit/2026-12-22/grodzisk-seasons-v1.json).

### Skierniewice — rośliny przy pałacu i korony (2026-12-22)

- [Skierniewice palac prymasowski.jpg](https://commons.wikimedia.org/wiki/File:Skierniewice_palac_prymasowski.jpg), Piotr Kożurno, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/): piksele krzewów, iglaków i żywopłotu użyte po przeróbce w `ground_*` Skierniewic. Przeróbka na CC BY-SA 4.0; aplikacja musi podać autora, licencję i fakt zmian. Pikseli pałacu nie użyto.
- [Tilia cordata, Lipa2009.jpg](https://commons.wikimedia.org/wiki/File:Tilia_cordata,_Lipa2009.jpg), ImreKiss, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/): liście w `crowns_*_back` Skierniewic, warunki jak dla Grodziska. [Raport](audit/2026-12-22/skierniewice-seasons-v1.json).

### Mszczonów — korony i iglak (2026-12-22)

- [Tilia cordata, Lipa2009.jpg](https://commons.wikimedia.org/wiki/File:Tilia_cordata,_Lipa2009.jpg), ImreKiss, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/): liście w `crowns_spring_*`, `crowns_summer_*` i `crowns_autumn_*` Mszczonowa, warunki jak dla Grodziska.
- [Skierniewice palac prymasowski.jpg](https://commons.wikimedia.org/wiki/File:Skierniewice_palac_prymasowski.jpg), Piotr Kożurno, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/): iglak w `crowns_*_front` Mszczonowa. Przeróbka na CC BY-SA 4.0; aplikacja musi podać autora, licencję i fakt zmian. [Raport](audit/2026-12-22/mszczonow-seasons-v1.json).

### Wiskitki — korony, iglaki i rabaty (2026-12-22)

- [Tilia cordata, Lipa2009.jpg](https://commons.wikimedia.org/wiki/File:Tilia_cordata,_Lipa2009.jpg), ImreKiss, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/): liście w `crowns_spring_*`, `crowns_summer_*` i `crowns_autumn_*` Wiskitek, warunki jak dla Grodziska.
- [Skierniewice palac prymasowski.jpg](https://commons.wikimedia.org/wiki/File:Skierniewice_palac_prymasowski.jpg), Piotr Kożurno, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/): iglaki w `crowns_*_front` i krzewy w `ground_*` Wiskitek. Przeróbka na CC BY-SA 4.0; aplikacja musi podać autora, licencję i fakt zmian. [Raport](audit/2026-12-22/wiskitki-seasons-v1.json).

### Żyrardów, kościół — nasadzenia i materiał roślin (2026-12-22)

- [Zdjęcie placu z 2024 r.](https://commons.wikimedia.org/wiki/File:Ko%C5%9Bci%C3%B3%C5%82_Matki_Bo%C5%BCej_Pocieszenia_w_%C5%BByrardowie_2024.jpg), Madryczlawiek, CC BY-SA 4.0: tylko referencja układu drzew i rabat, pikseli nie użyto.
- Lipa Horsta Bechtela, jesion użytkownika PanRedaktor, liście ImreKiss, rośliny Piotra Kożurno (opisane wyżej) oraz atlas opadłych liści ze zdjęć Dmitry Makeeva (CC BY-SA 4.0): piksele użyte po przeróbce w `zyrardow-kosciol/trunks_back.png`, `crowns_*_back.png` i `ground_*.png`. Warstwy pozostają na CC BY-SA 4.0; aplikacja musi podać autorów, licencje i fakt zmian. [Raport](audit/2026-12-22/kosciol-trunks-v1-seasons-v1.json).
