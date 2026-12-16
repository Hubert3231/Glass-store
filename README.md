# Glass Store

Sklep rozszerzeń dla przeglądarki **Glass Browser Ultimate**. Przeglądarka pobiera listę z pliku `index.json`
w tym repozytorium (`gb://store`) i instaluje wybrane rozszerzenia jednym kliknięciem.

## Rodzaje rozszerzeń

| Typ | Co zawiera | Plik |
|---|---|---|
| `wallpapers` | zestaw tapet (jpg / png / webp) | same obrazy |
| `themes` | motywy kolorystyczne paneli | `themes.json` |
| `presets` | gotowe układy i ustawienia wyglądu | `presets.json` |
| `quicklinks` | paczka ulubionych stron jako kafelki startowe | `links.json` |
| `userscript` | style i skrypty dla wybranych stron | `script.json` |

Każde rozszerzenie to folder `extensions/<id>/` z plikiem `extension.json`, obrazem `preview.jpg` (podgląd) i plikami rozszerzenia.

### extension.json
```json
{
  "id": "moje-tapety",
  "type": "wallpapers",
  "name": "Moje tapety",
  "version": "1.0.0",
  "author": "twoja-nazwa",
  "description": "Krótki opis po polsku.",
  "tags": ["tapety"]
}
```
Dla `userscript` dodaj `"permissions": ["youtube.com"]` – lista stron, na których działa (`*` = wszystkie).

### themes.json
Lista motywów: `name`, `kind` (`dark-glass`, `light-glass`, `dark-solid`, `light-solid`), kolory `win`, `p1`, `p2`, `p3`, `pb`, `accent`
(format `#RRGGBB`). Opcjonalnie: `fg`, `bar`, `tool`, `field`, `fieldBorder`, `hover`, `tabSel`, `tabIdle`, `panel`.

### presets.json
Lista układów: `name` i `settings`. Dozwolone ustawienia: `Accent`, `Density`, `TabStyle`, `TabLayout`, `IconPack`, `AnimBg`,
`Theme`, `UiStyle`, `SearchPos`, `ClockPos`, `Transparency`, `Backdrop`, `GlassDim`, `Glass`, `SideCompact`, `SideBookmarks`, `Animations`,
`AddressWidth`, `BookmarksBar`, `ShowTiles`, `ShowWidgets`, `ShowClock`, `ShowTitle`, `ShowSearch`, `ToolbarLeft`, `ToolbarRight`.

### links.json
Lista `{ "title": "Nazwa", "url": "https://strona.pl" }` (1–24 pozycji, tylko adresy https). Użytkownik dodaje je do swoich ulubionych jednym kliknięciem.

### script.json
`name`, `matches` (np. `["youtube.com"]` albo `["*"]`), `css` (style) i `js` (skrypt). Skrypty uruchamiają się dopiero po zgodzie
użytkownika podczas instalacji, na wypisanych stronach.

## Jak dodać rozszerzenie
1. Dodaj folder w `extensions/` według powyższych zasad.
2. Uruchom `python tools/build_index.py` (zbuduje `index.json` i sprawdzi poprawność) albo wyślij pull request – akcja GitHub zrobi to sama.
3. Gotowe – po chwili rozszerzenie pojawia się w sklepie.

## Bezpieczeństwo
- Przeglądarka pobiera pliki wyłącznie z tego repozytorium przez HTTPS i sprawdza sumę SHA-256 każdego pliku z `index.json`.
- Nie ma tu kodu natywnego – tylko dane (JSON, obrazy) oraz skrypty stron, które wymagają zgody.
- Pull requesty od innych osób przeglądaj uważnie, szczególnie pliki `script.json`.

## Licencja
Kod narzędzi: MIT. Tapety wygenerowane w tym repozytorium: CC0 (domena publiczna).
