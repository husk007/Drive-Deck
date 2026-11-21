# Dziennik produkcji tapet

## 2026-11-22 — rozpoczęcie assets-v1

- Użytkownik potwierdził warstwowy model: geometria, roślinność sezonowa, światła, niebo, Księżyc i osobne materiały pogody; mechanizmy aplikacji pozostają odłożone.
- Zdefiniowano 49 scen, 12 etapów każdej oraz 22 zadania współdzielone: razem 610 rekordów.
- Wygenerowano 8 obrazów. Pierwsza wersja Hiellego miała nieusunięte niebo (minimalne alfa 10), dlatego zastąpił ją kandydat v2.
- Do repo trafia 7 wybranych kandydatów PNG w assets/wallpapers/candidates/. Szczegóły, prompty i SHA-256 są w CANDIDATES.json.
- Sprawdzono odczyt PNG, rzeczywiste wymiary, kanał RGBA, zakres alfa, obecność całkowicie przezroczystych pikseli i sumy SHA-256.
- W oględzinach wykryto ucięcie czubka PKiN, połączone Słońce i poświatę oraz mgłę wymagającą sprawdzenia bocznych krawędzi. Te materiały mają REWORK.
- Pozostałe kandydaty wymagają pełnej kontroli. Nie wykonano dopasowania całego zestawu warstw ani złożeń kontrolnych. Żaden etap grafiki nie ma DONE.
- Osobny sprite drzewa nie jest przypisany do konkretnej sceny i nie zalicza etapu TRUNKS.
- Konfiguracja harmonogramu jest zapisywana po utworzeniu usługi w AUTOMATION.json i scheduler w BACKLOG.json. Brak pierwszego wykonanego przebiegu automatycznego.
