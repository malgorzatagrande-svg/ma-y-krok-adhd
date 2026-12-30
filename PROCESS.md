# Proces publikacji @maly.krok.adhd (co drugi dzień)

Uruchamiany codziennie przez zaplanowane zadanie. Kroki:

1. **Sprawdź markę.** Metricool `getBrandSettings`: marka `8658961` musi mieć
   `networksData.instagramData == "maly.krok.adhd"`. Jeśli nie — STOP, nic nie planuj.
   NIGDY nie publikuj na @gosiafi ani na żadnym innym profilu.
2. **Czy potrzebny nowy post?** `getScheduledPosts` (brand 8658961, Europe/Warsaw,
   od dziś do +7 dni). Ostatni post (zaplanowany lub opublikowany) = data w `posts/LOG.md`.
   Następny termin = ostatnia data + 2 dni, 10:00 Europe/Warsaw.
   Jeśli następny termin jest dalej niż za 48 h albo już jest zaplanowany post na ten dzień — STOP.
3. **Treść.** Kolejna seria z listy niżej (rotacja wg `posts/LOG.md`, bez powtórek tematu).
   Źródła: PDF-y w `/mnt/project-files/*.pdf`, ale własnymi słowami, nie kopiuj slajdów
   (materiały innych autorów, m.in. PsychoMEDIC). Ton: spokojny, konkretny, bez oceniania.
   Do czytelnika w formie męskiej („zrobiłem”, „jesteś zmęczony”). Bez obietnic medycznych.
4. **Grafika.** Karuzela 6 slajdów, `post.json` w formacie jak `posts/001/post.json`
   (slajd 1 = okładka, ostatni `dark` z CTA: komentarz/zapis/obserwuj).
   **Każdy post wygląda inaczej:** `render.py` sam dobiera paletę (sage, terracotta,
   fjord, birch, clay), kompozycję okładki (circle, arch, block, steps, split, frame),
   styl list i układ slajdów wewnętrznych na podstawie numeru posta NNN.
   Nie ustawiaj `"style"` ręcznie, chyba że kolejny post wyszedłby za podobny do poprzedniego
   (wtedy np. `"style": {"palette": "fjord", "cover": "arch", "lists": "cards"}`).
   Tytuł okładki: krótki haczyk, max ~6–8 słów. 1–2 kluczowe słowa w gwiazdkach
   (`"Nie czekaj na *czerwone.*"`) dostają kolor akcentu. Nie nadużywaj.
   Okładka ma automatycznie „przesuń →”, pozostałe slajdy kropki postępu.
   Render: `python3 template/render.py posts/NNN/post.json posts/NNN`.
   Obejrzyj każdy slajd (tekst nie może wychodzić poza kadr ani nachodzić na stopkę).
   Podpis w `posts/NNN/caption.txt`:
   - pierwsza linia: hook, w którym pada „ADHD” i temat (po tym Instagram i wyszukiwarka
     rozpoznają, komu pokazać post),
   - 2–3 krótkie akapity,
   - jedno główne CTA. Na zmianę: „Wyślij to komuś, kto…” (udostępnienia najmocniej
     pomagają dotrzeć do nowych osób), „Zapisz”, pytanie do komentarzy,
   - **3–5 hashtagów, nigdy więcej** (limit Instagrama to 5): zawsze #adhd #adhddorosłych
     #adhdwpracy plus 1–2 tematyczne.
5. **Wypchnij** `posts/NNN/` na `main`. Sprawdź, że każdy
   `https://raw.githubusercontent.com/malgorzatagrande-svg/ma-y-krok-adhd/main/posts/NNN/slideK.jpg`
   zwraca 200.
6. **Zaplanuj** `createScheduledPost`: blogId 8658961, providers instagram, type POST,
   media = 6 URL-i raw, mediaAltText = 6 krótkich opisów slajdów po polsku, text = caption, autoPublish true, draft false,
   publicationDate {dateTime, timezone: "Europe/Warsaw"}. Zweryfikuj `getScheduledPosts`.
7. **Dopisz** linię do `posts/LOG.md` (NNN | data | seria | tytuł) i wypchnij.

## Rolka raz w tygodniu (niedziela 18:00)
Rolki najlepiej docierają do osób, które jeszcze nie obserwują profilu. Karuzele zostają co drugi dzień.
Jeśli na najbliższą niedzielę nie ma zaplanowanej rolki i zostało do niej mniej niż 72 h:
1. `reels/RNN/reel.json` jak `reels/R01/reel.json`: 4–5 scen, razem 12–18 s, jeden pomysł.
   Pierwsza scena to haczyk, ostatnia „wyślij komuś” albo „obserwuj”. Forma męska.
2. `python3 template/reel.py reels/RNN/reel.json reels/RNN`, obejrzyj klatkę z każdej sceny.
3. Podpis według zasad wyżej. Wypchnij na `main`, sprawdź URL-e raw = 200.
4. `createScheduledPost`: type REEL, showReelOnFeed true, media = [reel.mp4],
   videoThumbnailUrl = cover.jpg, autoPublish true. Dopisz do `reels/LOG.md`.

## Raz w tygodniu: co działa
W niedzielę sprawdź w Metricool zasięg, udostępnienia, zapisy i nowych obserwujących dla każdego
posta i rolki. Częściej wracaj do serii z najlepszym wynikiem. Jeśli zasięg dalej wynosi 0,
napisz o tym wprost w podsumowaniu (to problem konta, nie treści).

## Serie (rotacja)
1. Gdzie pęka zadanie (łańcuch wykonania, 9 etapów)
2. Pauza przed „tak” (przeciążenie zobowiązaniami)
3. Sygnał żółty (wczesna sygnalizacja ryzyka opóźnienia)
4. Kamera, nie krytyk (opis zachowań zamiast etykiet)
5. Dla szefa (jak przełożony może wspierać osobę z ADHD)
6. Impulsywność bez etykiet (ABC, pauza, podwójna kontrola)
7. RESET (powrót po rozproszeniu, budżet przełączeń)
Kolejne: Mapa tarcia, Kontrakt przewidywalności, Dwie pętle, Informacja zwrotna bez etykiet.
