#!/usr/bin/env python3
"""같이읽기(Gachi Reading) 자동 점검 — Playwright.

사용: python3 test_gachi.py [url]
  url 생략 시 로컬 index.html을 임시 HTTP 서버로 띄워 점검.
"""
import functools
import http.server
import pathlib
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

BASE = pathlib.Path(__file__).resolve().parent.parent
results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail else ""))


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(BASE))
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{port}/index.html"


def run(url):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context()
        page = ctx.new_page()
        external = []
        page.on("request", lambda r: external.append(r.url) if not r.url.startswith(("http://127.0.0.1", "data:", "blob:")) else None)

        page.goto(url)
        page.wait_for_load_state("load")

        check("page loads with title", "같이읽기" in page.title(), page.title())
        check("h1 present", "같이읽기" in page.inner_text("h1"))

        # 1. sample loads
        page.click('[data-sample="1"]')
        page.wait_for_selector("#text .sent")
        sentences = page.locator("#text .sent").count()
        check("middle-school science sample loads 5 sentences", sentences == 5, f"count={sentences}")
        check("all words are spans", page.locator("#text .w").count() >= 30, f"words={page.locator('#text .w').count()}")

        # 2. word dialog + syllable split
        page.locator("#text .w", has_text="수증기").first.click()
        page.wait_for_selector("#word-dialog[open]")
        body = page.inner_text("#word-body")
        check("dialog splits word into syllables", "수 · 증 · 기" in body, body.replace("\n", " | "))
        check("dialog shows glossary meaning", "물이 기체로 변한 것" in body)
        check("dialog closes", (page.click("#word-close"), not page.locator("#word-dialog").get_attribute("open") is not None)[1])

        # 3. word cards
        page.locator("#text .w", has_text="수증기").first.click()
        page.wait_for_selector("#word-dialog[open]")
        page.click("#word-add")
        page.click("#word-close")
        cards = page.locator("#cards-list li").count()
        check("word card added", cards == 1, f"cards={cards}")
        check("cards-empty hidden", page.locator("#cards-empty").is_hidden())
        check("card has syllable split", "수 · 증 · 기" in page.inner_text("#cards-list li"))
        check("add button marks added", "담았" in page.inner_text("#word-add") or "Added" in page.inner_text("#word-add"), page.inner_text("#word-add"))

        # 4. presets
        page.click('[data-preset="easy"]')
        check("easy preset sets 120% size", page.input_value("#scale") == "120", page.input_value("#scale"))
        check("easy preset sets line height 2.5", page.input_value("#lh") == "25")
        check("easy preset sets letter spacing 0.03em", page.input_value("#ls") == "3")
        fs = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--font-scale').trim()")
        check("easy preset applies CSS var", fs == "1.2", fs)
        page.click('[data-preset="big"]')
        check("big preset sets 170%", page.input_value("#scale") == "170")
        page.click('[data-preset="basic"]')
        check("basic preset restores 100%", page.input_value("#scale") == "100")

        # 5. language toggle
        page.click("#btn-lang")
        check("language toggle -> English heading", "Gachi Reading" in page.inner_text("h1"), page.inner_text("h1"))
        check("language toggle -> English button", "High contrast" == page.inner_text("#btn-contrast"))
        check("html lang=en", page.evaluate("document.documentElement.lang") == "en")
        page.click("#btn-lang")
        check("language toggle back -> Korean", page.inner_text("#btn-contrast") == "고대비")

        # 6. keyboard sentence navigation
        page.locator("#reader").focus()
        page.keyboard.press("ArrowRight")
        page.keyboard.press("ArrowRight")
        cur_sent = page.evaluate("document.querySelector('.w.current').closest('.sent').dataset.i")
        check("ArrowRight moves to sentence 2", cur_sent == "2", f"sent={cur_sent}")
        page.keyboard.press("ArrowLeft")
        cur_sent = page.evaluate("document.querySelector('.w.current').closest('.sent').dataset.i")
        check("ArrowLeft moves back to sentence 1", cur_sent == "1", f"sent={cur_sent}")
        aria = page.get_attribute("#bar", "aria-valuenow")
        check("progressbar aria-valuenow updates", aria == "20", f"aria={aria}")

        # 7. reading aids toggles
        page.click("#btn-focus")
        check("focus line toggle pressed", page.get_attribute("#btn-focus", "aria-pressed") == "true")
        page.click("#btn-focus")
        page.click("#btn-contrast")
        check("high contrast dataset", page.evaluate("document.documentElement.dataset.contrast") == "high")
        page.click("#btn-contrast")
        page.click("#btn-dark")
        check("dark theme dataset", page.evaluate("document.documentElement.dataset.theme") == "dark")
        page.click("#btn-dark")

        # 8. persistence after reload
        page.reload()
        page.wait_for_selector("#text .sent")
        check("source persists after reload", page.locator("#text .sent").count() == 5)
        check("cards persist after reload", page.locator("#cards-list li").count() == 1)

        # 9. clear
        page.click("#btn-clear")
        check("clear empties text", page.locator("#text .sent").count() == 0)

        # 9b. paste custom text -> load
        page.fill("#source", "첫 번째 문장입니다. 두 번째 문장입니다! 세 번째 문장입니다?")
        page.click("#btn-load")
        check("pasted text splits into 3 sentences", page.locator("#text .sent").count() == 3, f"{page.locator('#text .sent').count()}")

        # 9c. play button toggles state (stub the speech engine so headless timing is deterministic)
        page.evaluate("if(window.speechSynthesis){ window.speechSynthesis.speak = function(){}; window.speechSynthesis.cancel = function(){}; }")
        page.click("#btn-play")
        label = page.inner_text("#btn-play")
        check("play button switches to pause", ("멈춤" in label) or ("Pause" in label), label)
        page.click("#btn-play")
        label = page.inner_text("#btn-play")
        check("second click stops", ("소리로 읽기" in label) or ("Read aloud" in label), label)

        # 9d. other samples load
        page.click('[data-sample="0"]')
        check("sample 0 loads", page.locator("#text .sent").count() == 6, f"{page.locator('#text .sent').count()}")
        page.click('[data-sample="2"]')
        check("sample 2 loads", page.locator("#text .sent").count() == 4, f"{page.locator('#text .sent').count()}")

        # 10. no external requests
        check("no external network requests", len(external) == 0, "; ".join(external[:3]))

        browser.close()


def main():
    if len(sys.argv) > 1:
        url = sys.argv[1]
        srv = None
    else:
        srv, url = serve()
    try:
        run(url)
    finally:
        if srv:
            srv.shutdown()
    fails = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(fails)}/{len(results)} passed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
