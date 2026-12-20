# 같이읽기 · Gachi Reading

**A reading scaffold that reads along with you.** One HTML file, no account, no install — for Korean learners who need the page to fit the reader instead of the other way round.

- **Live:** https://qkrrkdhzdl-arch.github.io/gachi-reading/
- **Code:** this repository — one file, `index.html`, under 40 KB, no dependencies.
- **Built for:** ConstructEd 2026.

![Reading view](docs/screenshots/01-reading.png)
![Word dialog with syllable split and meaning](docs/screenshots/02-word-dialog.png)
![Word cards collected while reading](docs/screenshots/03-word-cards.png)
![English interface](docs/screenshots/04-english.png)

---

## The problem

A classroom assigns one page, at one size, to every student. Reading is not the same job for everyone on that page:

- a reader with **dyslexia** loses the line when spacing is tight and the eye has to travel far;
- a reader with **low vision** cannot make the text big without a reader app;
- a **slow or emerging reader** who has to decode an unfamiliar word stops at the word and loses the sentence;
- and in a Korean classroom the tools that help most are usually **installed apps with accounts and subscriptions** — which a school device does not let a student install, and which a family may not be able to pay for.

So the students who need the most accommodation get the least, and the text stays exactly where it was.

Gachi Reading takes the opposite route: if the tool is just a web page, then any browser — an old phone, a school PC, a tablet — already has the platform it needs.

## What it does

1. **Put in a text.** Paste any Korean text, or start from one of the three built-in samples (primary social studies, middle-school science, Korean history).
2. **Fit the page to the reader.**
   - text size 90–220 %, line spacing 1.5–3.0, letter spacing 0–0.12 em
   - sans / serif typeface, high-contrast and dark modes, a large-print print layout
   - *highlight the line* and *dim what was read* — the two aids a reader reaches for when they lose their place
   - three one-tap **reading profiles** — *Easy to read*, *Large print*, *Default*
3. **Read together.**
   - reads aloud **sentence by sentence** with the speech engine already on the device (`ko-KR`), highlighting the word being spoken as it goes (word-level highlighting relies on speech-boundary events, which Chrome and Edge report; where a browser does not report them the sentence is still read, only the word-by-word marker stands still)
   - sentence navigation with `←` `→`, play/pause with `Space`
   - tap any word: it is **split into syllables** (수 · 증 · 기) and read on its own; nine hard words in the samples also carry a short meaning
4. **Collect words.** Any word you tap can go on a **word card** — word, syllables, meaning — and the list is kept on the device so a learner can come back to it. Copy the list as text in one press.
5. **English / 한국어 interface** — one toggle in the header. Korean is the default; the English mode is for teachers, parents and judges who do not read Korean.

## Why it is built the way it is

- **One file, zero requests.** `index.html` carries its own CSS, JS and data. There is no build step, no CDN, no web font, no analytics, no external image. Once the page has loaded it keeps working **offline** — which is what a classroom with a flaky connection (or a subway ride) actually needs.
- **Nothing is sent anywhere.** The text you paste, your reading position, settings and word cards live in `localStorage` on the device only. There is no server to send them to.
- **Accessibility is the product, not a checklist.** The page is usable from the keyboard alone, every state change is announced (`aria-live`, `aria-pressed`, a real `role="progressbar"`), the word dialog is a native `<dialog>`, and the colour pairs were chosen for contrast — measured ratios are below.

| Pair | Ratio |
|---|---|
| Body text on page (default) | 16.50 : 1 |
| Muted text on page (default) | 6.41 : 1 |
| White on accent (buttons) | 6.50 : 1 |
| Text on highlight mark (default) | 13.35 : 1 |
| Dark theme body / muted | 16.04 : 1 / 9.23 : 1 |
| Dark theme text on highlight mark | 5.48 : 1 |
| High-contrast theme body | 21.00 : 1 |
| High-contrast text on accent soft | 19.56 : 1 |

  The lowest of the nine measured pairs is 5.48 : 1 — above WCAG AA (4.5 : 1).

- **Small and honest.** No AI, no model, no inference — the tool does four concrete things well and says what it does not do.

## Automated checks

`tests/test_gachi.py` drives the real page in headless Chromium (Playwright): **36 checks, 36 passing** — sample loading and sentence splitting, word dialog with syllable split and meaning, word-card add and persistence, the three reading profiles, English/Korean toggle, keyboard sentence movement and the progress bar's `aria-valuenow`, contrast/dark/focus toggles, reload persistence, clearing, pasted text, the play/pause toggle, and a request listener confirming **zero external network requests**.

```bash
pip install playwright && playwright install chromium
python3 tests/test_gachi.py            # local file
python3 tests/test_gachi.py <url>      # live site
```

## Limits

- Speech quality depends on the device's Korean voice (`ko-KR`); on a device with no Korean voice pack, read-aloud is silent and only the layout/word aids remain. Word-level highlighting depends on boundary events from the browser; where those are not reported the sentence is still read aloud but the word marker does not advance.
- The built-in glossary is nine words from the three samples. Any other word gets the syllable split and its own read-aloud, not a dictionary meaning.
- The word cards and reading position stay on one device; there is no sync between devices.
- The interface is Korean/English only.

## What's next

- A **teacher view**: hand out a text with a reading profile pre-set (a link that encodes the settings), so a class set can be differentiated without installing anything.
- **Glossary without a server**: a small offline word list for the most common school subjects, and a tap-to-add-your-own meaning for the teacher.
- **Reading log**: time on task and words collected, shown only to the learner, to help a teacher notice who is stalling where.
- **Classroom pilot**: the honest next test is a handful of students who normally use text-to-speech or large print, and asking whether the page gets out of their way.

## Credits

- Built by **Gaon Park (박가온)**.
- No third-party libraries, fonts, images or datasets. Browser standards only: Web Speech API, `localStorage`, `<dialog>`, CSS custom properties.

---

### 한국어 요약

글자를 크게, 줄을 넓게, 읽는 곳을 표시해 눈이 줄을 놓치지 않게 돕고, 기기에 내장된 음성으로 문장을 읽어 주며, 모르는 낱말을 누르면 음절로 나누어 보여 주는 **단일 HTML 읽기 도우미**입니다. 인터넷 연결 없이도 동작하고, 입력한 글과 모은 낱말은 기기 밖으로 나가지 않습니다. 상단의 **English** 버튼으로 영어 화면으로 바꿀 수 있습니다.
