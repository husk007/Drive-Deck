# Tapety warstwowe — specyfikacja materiałów

## Cel i stan dokumentu

Każda lokalizacja ma być sceną złożoną z osobnych materiałów. Ten sam kadr pozwoli później pokazać różne pory dnia, sezony, pogodę i fazę Księżyca bez generowania całej tapety dla każdej kombinacji.

**Ten dokument określa wymagania toru materiałów graficznych.** Zgodnie z [planem produkcji](wallpapers/PRODUCTION-PLAN.md) prosty odtwarzacz PNG/manifestu i CI/APK powstają równolegle z pilotem. Nie czekają na 49 scen. Pobieranie pogody, obliczenia astronomiczne, GPS i pełne animacje następują po dowodzie poprawności kontraktu. Ten dokument nie potwierdza istnienia plików ani wykonania testów. Wygenerowany obraz jest materiałem koncepcyjnym, dopóki nie przejdzie kontroli geometrii, przezroczystości i dopasowania warstw.

**Aktualizacja 28.11.2026:** niezależny katalog REF+BASE wszystkich 49 scen może powstawać równolegle z pilotem na własnych zaakceptowanych zależnościach. Nie zmieniono kontraktu materiałów ani końcowego QA. Zobacz [plan](wallpapers/PRODUCTION-PLAN.md) i [specyfikację produktu](PRODUCT-SPEC.md).

## 1. Wspólny kadr i format

Preferowany format główny: **2048 × 1152 px, proporcje 16:9, PNG RGBA, 8 bitów na kanał, sRGB, zwykły kanał alfa bez premultiplikacji**. Faktyczny natywny rozmiar odczytujemy z pliku i zapisujemy w camera.json. Inny natywny rozmiar, np. 1672 × 941, jest dopuszczalny; wszystkie warstwy tej samej sceny muszą później zachować identyczne wymiary i kadr. Nie powiększamy materiału, aby pozornie spełnić deklarację 4K. Jest to format materiałów, a nie deklaracja rozdzielczości ekranu Toyoty. Docelowy kadr dla samochodu wymaga później sprawdzenia rzeczywistego obszaru wyświetlania.

Wszystkie warstwy przypisane do jednej sceny mają identyczne wymiary. Przezroczyste marginesy pozostają częścią pliku: nie przycinamy każdej warstwy do obrysu obiektu. Pusty obszar oznacza alfa 0, a nie czarne tło ani narysowaną szachownicę.

Po zatwierdzeniu kadru zamrażamy:

- pozycję i kierunek kamery, perspektywę oraz skalę obiektów;
- położenie horyzontu i punktów zbiegu;
- obrysy budynków i położenie okien;
- punkty styku budynków i pni z podłożem;
- położenie korzeni, rozgałęzień i nasad koron.

Opis sceny podaje te punkty w pikselach wspólnego płótna, licząc od lewego górnego rogu. Wariant sezonu lub oświetlenia nie może zmieniać kadru. Osobne tekstury współdzielone, np. tarcza Księżyca, mogą mieć własny rozmiar; ich skala i miejsce użycia muszą zostać zapisane w opisie sceny.

## 2. Zestaw materiałów dla lokalizacji

| Materiał | Zawartość i wymagania |
|---|---|
| `terrain_far.png` | Odległy teren i stała sylweta krajobrazu. Bez nieba, mgły, śniegu i zmiennej roślinności. |
| `terrain_near.png` | Podłoże bliższe kamerze: bruk, skała, ścieżka, brzegi. Neutralna sucha powierzchnia. |
| `architecture.png` | Jeden rzeczywisty widok zabudowy. Neutralne kolory materiałów, bez wmalowanego nocnego światła, kierunkowych cieni, odbić pogody i sezonowych dekoracji. |
| `trunks_back.png`, `trunks_front.png` | Stałe pnie i gałęzie, rozdzielone według położenia za architekturą i przed nią. |
| `crowns_<season>_<depth>.png` | Cztery komplety koron: `spring`, `summer`, `autumn`, `winter`; głębokość `back` lub `front`. Korony pasują do tych samych pni. Zima drzew liściastych może oznaczać pustą warstwę koron; iglaste zachowują swój charakter. |
| `windows_mask.png` | Maska obszarów okien, które mogą emitować światło. Bez zmiany kształtu okien. |
| `lamps_mask.png` | Osobna maska źródeł światła w lampach. Obudowy opraw pozostają w warstwie architektury lub terenu. |
| `light_on_surfaces.png` | Dopasowana warstwa iluminacji padającej na mury i podłoże. Bez księżycowej poświaty i pogody. |
| `light_glow.png` | Miękkie poświaty źródeł światła, odrębne od masek okien i oświetlenia powierzchni. |
| `wetness_mask.png` | Maska powierzchni, które mogą ciemnieć lub nabierać połysku po zamoczeniu. Nie zawiera deszczu. |
| `snow_cover_back.png`, `snow_cover_front.png` | Zalegający śnieg na podłożu, parapetach, dachach i gałęziach. Nie zawiera spadających płatków. |
| `occlusion_back.png`, `occlusion_main.png`, `occlusion_front.png` | Pomocnicze obrysy obiektów zasłaniających inne warstwy. Prześwity w arkadach i kratownicach zachowują właściwy kształt. |

Nazwy z `<season>` i `<depth>` opisują wzór nazewnictwa, nie gotowe pliki. Zestaw można uprościć tam, gdzie scena nie zawiera danego elementu. Jeśli jedne rośliny lub powierzchnie leżą za obiektem, a inne przed nim, materiały trzeba rozdzielić; jedna płaska maska nie zastępuje informacji o głębokości.

Bazowe materiały mają być neutralne, bez wmalowanego efektu oświetlenia (*unlit*). Dopuszczalna jest delikatna, stała informacja o głębi szczelin, ale nie nocny niebieski zafarb, świecące okna lub cień konkretnego położenia Słońca. Maska techniczna ma biały kolor RGB, a jej kanał alfa określa siłę działania od 0 do 255.

## 3. Materiały współdzielone

Niebo, gwiazdy i zjawiska atmosferyczne nie należą do obrazu architektury. Przygotowujemy osobno spokojne tła nieba oraz tekstury do późniejszego sterowania ich kolorem i jasnością.

**Księżyc:** jedna pełna, neutralna tekstura tarczy na przezroczystym tle. Faza będzie później wyznaczana płynną maską oświetlenia; nie tworzymy ośmiu całych tapet ani ośmiu nieruchomych niebios. Tekstura nie powinna zawierać poświaty, gwiazd, chmur ani cienia fazy. Poświata jest osobnym materiałem.

**Słońce:** osobna tarcza i osobna miękka poświata. Żaden z tych elementów nie może być na stałe wmalowany w dach, góry lub chmury.

**Pogoda:** osobne materiały chmur, deszczu, mgły, gradu i padającego śniegu. Mają nadawać się do późniejszego przesuwania, powtarzania i zmiany intensywności. W tym etapie nie powstaje działająca animacja. Chmury i mgła wymagają łagodnych krawędzi; tekstury oznaczone jako powtarzalne muszą zostać sprawdzone pod kątem widocznego szwu.

Padający deszcz i mokre powierzchnie to dwa odrębne stany. Tak samo rozdzielamy opad śniegu od jego zalegania. Materiały muszą umożliwiać późniejsze pokazanie mokrej ulicy po zakończeniu deszczu oraz śniegu na dachach przy bezchmurnym niebie.

## 4. Kolejność składania

Poniższa kolejność jest punktem wyjścia dla opisu sceny. Podział według głębokości ma pierwszeństwo przed nazwą materiału.

| Pozycja | Warstwa |
|---:|---|
| 1 | Niebo |
| 2 | Gwiazdy |
| 3 | Słońce lub Księżyc wraz z osobną poświatą |
| 4 | Wysokie chmury zasłaniające ciała niebieskie |
| 5 | Odległy teren |
| 6 | Atmosfera między dalekim terenem a główną sceną: mgła, chmury niskie, odległy opad |
| 7 | Roślinność za zabudową: pnie i dopasowane korony |
| 8 | Główna architektura i podłoże z przypisanymi maskami mokrości oraz śniegiem |
| 9 | Światła związane z architekturą: okna, lampy, iluminacja i poświaty |
| 10 | Roślinność oraz pozostałe obiekty pierwszego planu, wraz z ich mokrością i zalegającym śniegiem |
| 11 | Atmosfera przed obiektami: mgła, deszcz, grad i padający śnieg |
| 12 | Stałe elementy najbliższego planu, jeżeli występują w danym kadrze |

Element z pozycji 12 może potrzebować własnej porcji opadu przed nim; należy to opisać jako rozdzielenie warstwy atmosfery, a nie wmalowywać opad w obiekt. Mokrość, śnieg i światło muszą być przypisane do właściwych powierzchni. Nie wolno nakładać ich jednym globalnym obrazem przez obiekty, które powinny je zasłaniać.

## 5. Kontrola przed uznaniem materiału za gotowy

- **Zgodność miejsca:** bryła i kadr odpowiadają wybranemu obiektowi; nie połączono odległych zabytków.
- **Format:** wszystkie warstwy sceny mają umówione wymiary, profil koloru i rzeczywisty kanał alfa.
- **Alfa:** kontrola na białym, czarnym i kolorowym tle; brak prostokątnego tła, szachownicy, jasnych obwódek i poszarpanych krawędzi.
- **Prześwity:** arkady i kratownice przepuszczają tło tam, gdzie powinny; zwykłe ciemne okna nie stają się przypadkowo dziurami w budynku.
- **Dopasowanie warstw:** nakładanie w skali 100% nie ujawnia przesunięcia okien, dachów, pni, masek ani podłoża. Zmiana sezonu nie porusza rośliną.
- **Światło:** wyłączenie warstw światła usuwa emisję i poświaty; neutralna baza nie pozostaje nocną ilustracją.
- **Pogoda:** wyłączenie atmosfery usuwa wszystkie opady i mgłę. Mokrość i zalegający śnieg można oceniać osobno.
- **Głębia:** opad i mgła występują po właściwej stronie obiektów; śnieg i światło nie przechodzą przez przesłony.
- **Kadr:** istotne elementy nie są przypadkowo ucięte; dopasowanie do docelowego ekranu Toyoty pozostaje osobnym późniejszym sprawdzeniem.
- **Status:** zaakceptowana wizualnie koncepcja nadal nie jest materiałem produkcyjnym, dopóki powyższe punkty nie zostaną rzeczywiście zweryfikowane.

Do każdej sceny należy dołączyć krótki spis istniejących materiałów, opis kadru, źródło referencji i informację, które kontrole wykonano. Brakującą warstwę oznaczamy jako brakującą; nie zastępujemy jej deklaracją, że zostanie kiedyś wygenerowana.


## 6. Doprecyzowanie po audycie 22.11.2026

- PNG paletowe 8-bit z tRNS są dopuszczalne dla shared, gdy rzeczywiste dekodowanie daje prawidłową alfę i zaakceptowany obraz. Nieprzezroczyste niebo jest poprawnym tłem. Przepisanie ubogiej palety na RGBA nie odtwarza utraconej faktury.
- Materiałową maskę architektury należy odróżnić od przesłony w określonej relacji głębi; bliska donica i odległa fasada mogą wymagać osobnych masek.
- Punkty kontroli krawędzi nie są automatycznie kotwicami korzeni. Korzeń wymaga dowodu miejsca nasadzenia i testu lokalnego przesłaniania.
- Kompozyt kontrolny powstaje po każdej nowej warstwie. Etap PREVIEW zachowuje kompletną macierz podglądów odbiorowych, ale nie jest pierwszym momentem sprawdzania złożenia.
- Automatyczny walidator formatu/hashów nie ocenia miejsca, stylu ani semantyki. Techniczny PASS, odbiór etapu i integracja w aplikacji są rozdzielone.
