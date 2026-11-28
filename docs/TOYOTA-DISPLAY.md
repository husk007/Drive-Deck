# Ekran Toyoty Corolla E210 (2019) — wymagania DriveDeck

Toyota reklamowała fabryczną jednostkę Touch 2 z ekranem o przekątnej 8 cali.
Przekątna **nie określa rozdzielczości pikselowej**. Dokładnej rozdzielczości
konkretnego egzemplarza nie potwierdzono.

## Założenia

- Żadnych założonych na sztywno 800×480 ani 1280×720 jako rozdzielczości auta.
- Dla natywnego Androida: Compose Canvas wypełnia **rzeczywisty obszar widoku**,
  także wtedy, gdy interfejs Android Auto zajmuje część ekranu.
- Dla potencjalnej integracji AA Suite: SurfaceContainer dostarcza szerokość,
  wysokość i DPI. Adapter musi używać tych wartości, a nie rozmiaru telefonu.
- Widżety o minimalnym celu dotykowym 48 dp; priorytet ma czytelność.
- Tapeta bez płynnych efektów rozpraszających; regionalna scena obliczana w locie
  w proporcjach do rozmiaru Canvas (rysunek wektorowy, nie bitmapa).
- Na etapie testów logcat zawiera wiersze **DriveDeck/Viewport** z wymiarami
  faktycznie przydzielonego obszaru aplikacji.

## Macierz QA (symulacje, NIE specyfikacja Toyoty)

| Wymiary symulowanego obszaru | Proporcje | Weryfikacja |
| --- | --- | --- |
| 800×480 | 5:3 | Mały ekran, brak uciętych kafelków |
| 1024×600 | 1.71:1 | Marginesy, 48 dp obszary dotykowe |
| 1280×720 | 16:9 | Szeroki pulpit, tapeta bez rozciągania |
| 1920×720 | 8:3 | Bardzo szeroki ekran i marginesy |
| 1280×720, 320 dpi | 16:9 | Poprawne operowanie w dp, nie px |

Dodatkowo po połączeniu z autem warto sprawdzić: rzeczywiste wymiary okna,
obecność systemowego paska Android Auto, możliwość obsługi dotykiem,
odległość przycisków od krawędzi, widoczność w dzień/noc i orientację.

**Od 28.11.2026:** DriveDeck jest aplikacją Android Auto (Car App Library). Rzeczywisty
rozmiar i DPI ekranu Corolli zapisze się w logcat jako **DriveDeck/CarViewport** po otwarciu
DriveDeck w Android Auto (`adb logcat -s DriveDeck/CarViewport`). Pulpit w aucie rysowany jest
w tym rozmiarze, a tekst mieści się w obszarze stabilnym podanym przez hosta.

**Ważne:** AA Anything to nieoficjalna metoda projekcji. Ani projekt, ani
przechodzące testy jednostkowe nie potwierdzają zgodności z fabryczną Corollą.
Test wyłącznie podczas postoju.
