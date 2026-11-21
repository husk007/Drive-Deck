# Żyrardów — zaakceptowane motywy i integracja

## Dwa niezależne motywy (zaakceptowany kierunek wizualny)
1. `zyrardow_church` — kościół Matki Bożej Pocieszenia: dwie smukłe wieże, miedziano-zielone hełmy, ceglana neogotycka fasada, rozeta, plac przed wejściem. Osobny kadr, bez fabryk w bezpośrednim sąsiedztwie.
2. `zyrardow_hiellego` — ulica Hiellego: brukowana ulica, zabudowa fabryczna po obu stronach, charakterystyczny kryty łącznik nad ulicą, nasadzenia i latarnie. Bez kościoła.

Zdjęcia referencyjne zostały przesłane w rozmowie. Nie traktować wygenerowanych obrazów jako dokumentacji architektonicznej. Przed publikacją sprawdzić geometrię, detale i prawa do użytych materiałów.

## Reguły renderowania
- Wybór miasta: `ZYRARDOW`; użytkownik może przełączać dwa motywy i ustawić ulubiony, ewentualnie rotację na postoju.
- Wariant bazowy: szeroki kadr 16:9, bez napisów, widżetów i ikon wypalonych w obrazie; zachować bezpieczne marginesy pod lewy panel i widżety.
- Pora roku: osobne warstwy roślinności, nie zmieniać kształtów budynków.
- Doba: korekta ekspozycji, nieba i świateł, bez nieprawdziwego przesuwania obiektów.
- Pogoda: niezależne, dyskretne warstwy chmur/deszczu/śniegu/mgły; brak danych pogodowych = stan nieznany.
- Księżyc: osobna warstwa astronomiczna, a nie księżyc na stałe wklejony w grafikę. Nie pokazywać go, jeśli jest poniżej horyzontu; wymagane przyszłe obliczenie pozycji.
- Animacja: delikatna i ograniczana w czasie jazdy; możliwość całkowitego wyłączenia.
- Offline: ostatnia zapisana scena i warstwy lokalne; data aktualizacji danych.

## Stan implementacji
- [x] Dwa motywy i ich wymagania opisane w dokumentacji.
- [x] Poprawiono kolejność rysowania Księżyca na Canvas (wcześniej zakrywało go niebo).
- [ ] Przenieść zaakceptowane pliki graficzne do zasobów aplikacji. Sam obraz wygenerowany w czacie nie jest jeszcze plikiem w repo.
- [ ] Dodać selektor `zyrardow_church` / `zyrardow_hiellego` do UI i ustawień.
- [ ] Dodać renderowanie warstw grafiki, zachowanie proporcji i kadrowanie do rzeczywistego viewportu.
- [ ] Zintegrować pogodę, astronomię, animacje i cache.
- [ ] Zweryfikować kompilację oraz ekran Toyoty na postoju.

## Akceptacja
Na obu scenach budynki muszą pozostać rozpoznawalne, a układ nie może łączyć niezwiązanych obiektów. Wersje jesień/noc są referencyjne, ale nie stanowią jeszcze gotowych dynamicznych tapet.
