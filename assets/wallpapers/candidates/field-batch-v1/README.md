# DriveDeck — aktywne tapety. Pakiet scen P0 i Hiellego

Pakiet zawiera 38 warstw graficznych PNG RGBA i podglądy ich złożenia. Wszystkie warstwy mają wspólne płótno 1672 × 941 px, kolory sRGB i zwykły kanał alfa.

## Sceny P0 i druga scena pilotażowa

Każdy z dziesięciu katalogów zawiera architekturę, dalszy teren i bliższy teren. W Gdańsku i Gdyni bliższa warstwa jest taflą wody. Ułóż od dołu niebo, `terrain_far.png`, `terrain_near.png`, `architecture.png`. Podglądy JPEG pokazują tę samą statyczną bazę na jasnym i ciemnym niebie. Każdy zestaw ma manifest z sumami kontrolnymi, kolejnością i punktami granicy warstw.

- Żyrardów • Kościół Matki Bożej Pocieszenia
- Warszawa • PKiN od Parku Świętokrzyskiego
- Kraków • Sukiennice
- Gdańsk • Żuraw nad Motławą
- Wrocław • Stary Ratusz
- Poznań • Ratusz
- Łódź • rynek Manufaktury
- Katowice • Spodek
- Gdynia • Dar Pomorza
- Szczecin • Wały Chrobrego

Status materiałów bazowych `REVIEW`. Dla każdego zestawu suma warstw pokrywa dokładnie wszystkie widoczne piksele mastera po wydzieleniu nieba. Żaden z pikseli nie jest współdzielony między trzema warstwami. Szczegóły brył i otoczenia wymagają porównania z fotografiami. W Manufakturze w bazie pozostały drobne krzewy w donicach. W Gdyni część najcieńszego olinowania wymaga jeszcze kontroli w rozmiarze 100%.

## Żyrardów, ul. Hiellego

W katalogu `scenes/zyrardow-hiellego/` są dwa skorygowane pnie i sześć koron do wariantu demonstracyjnego. Użyj istniejącej bazy `hiellego-base-v7`. Po bazie nałóż tylny pień i tylną koronę, potem przedni pień i przednią koronę. Zimą użyj samych pni. Manifest kotwic opisuje punkty styku w donicach. Podglądy pokazują rzeczywiste złożenie warstw, w tym zimę bez liści.

Pnie sprawdzono w złożeniu z bazą demonstracyjną, której oryginalną sumę SHA-256 odtworzono z archiwum. Położenie donic i nasadzeń względem rzeczywistej ulicy oraz lokalne przesłony pozostają do odbioru. Pnie i korony mają status kandydata. Każda para sezonowa pochodzi z jednej tekstury liści, dopasowanej osobno do obu drzew. Warstwy sezonowego podłoża mają odrębną kolejkę.

## Podgląd i kontrola

`podglad_scen.jpg` zawiera wszystkie sceny. Pliki PNG są źródłem do składania tapety. Warianty pogodowe i przełączanie warstw będą obsługiwane przez silnik aplikacji.
