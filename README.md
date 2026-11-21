# AA Launcher / DriveDeck

Eksperymentalny pulpit na Androida, przygotowywany do testow w Android Auto w Toyocie Corolli.

## Plan realizacji

- Baza: [Open Car Project](https://github.com/maldos23/open-car-project) na licencji Apache-2.0.
- Oryginalny kod jest pobierany do katalogu `upstream/` w GitHub Actions, a modyfikacje DriveDeck pozostaja osobno w `overlay/` i `scripts/`.
- Pierwszy dodatek: minimalistyczne tlo zmieniane wedlug regionu Polski i pory dnia, bez rozpraszajacych animacji.
- Testy na Androidzie 16 przez AA Anything, w zaparkowanym samochodzie.

## Budowanie

Wejdz w **Actions > Build DriveDeck APK > Run workflow**. Po udanym uruchomieniu pobierz artefakt `drivedeck-debug-apk` z zakladki uruchomienia.

Workflow pobiera ustalony commit Open Car Project, naklada rozszerzenia, uruchamia testy i tworzy APK. Gdy GitHub pozwala na zapis przez Actions, zrodla bazowe beda tez zaimportowane do `upstream/` w repozytorium.

## Zastrzezenia

AA Launcher nie jest oficjalnym zamiennikiem systemowego Android Auto. Wyswietlanie aplikacji przez AA Anything jest nieoficjalne. Nie potwierdzono jeszcze zgodnosci ze sprzetem Toyoty ani finalnego wyniku kompilacji. Testy uruchamiaj na postoju.

## Licencje

Open Car Project: Apache-2.0, https://github.com/maldos23/open-car-project. Prawa autorow, LICENSE i NOTICE pozostaja w kopiowanych zrodlach. Rozszerzenia DriveDeck nie kopiuja kodu AA Anything ani AA Suite.
