"""Run from the repo root with fonttools[woff] and Playwright Chromium."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from os import getenv
from threading import Thread

from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright


with TTFont("fonts/Dotrix.woff2") as font:
    assert font["name"].getDebugName(5) == "Version 0.120"
    axes = {axis.axisTag: (axis.minValue, axis.maxValue) for axis in font["fvar"].axes}
    assert axes == {"LINE": (0, 100), "DOTS": (30, 140), "SQRE": (0, 100), "opsz": (14, 48)}

with ThreadingHTTPServer(("127.0.0.1", 0), SimpleHTTPRequestHandler) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=getenv("CHROMIUM_PATH"))
    for motion in ("no-preference", "reduce"):
        page = browser.new_page(reduced_motion=motion, viewport={"width": 375, "height": 812})
        page.goto(f"http://127.0.0.1:{server.server_port}/")
        page.locator("#sample").click()
        page.wait_for_function("document.querySelector('#msg').textContent.includes('two.')")
        assert "Shiv on" in page.locator("#msg").inner_text()
        if motion == "reduce":
            assert page.locator("#msg > *").first.evaluate("el => getComputedStyle(el).transitionDuration") == "0s"
        page.wait_for_selector("#msg .doubt:not(.raw)")
        assert "another reading" in page.locator("#note").inner_text()
        page.locator("#msg .doubt").press("Enter")
        page.get_by_role("button", name="Siobhan", exact=True).press("Enter")
        assert page.locator("#msg").text_content() == "Tell Siobhan we meet at two."
        assert page.locator("#msg .doubt").count() == 0
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        widths = page.evaluate("""async () => {
          const faces = await document.fonts.load('32px Dotrix');
          if (!faces.length) throw Error('Missing Dotrix');
          const text = document.createElement('span');
          text.style.cssText = 'position:absolute;font:32px Dotrix;font-feature-settings:"ss20" 1';
          text.textContent = 'Saving';
          document.body.append(text);
          return [0, 50, 100].map(value => {
            text.style.fontVariationSettings = '"LINE" ' + value;
            return text.getBoundingClientRect().width;
          });
        }""")
        assert widths[0] > 0 and len(set(widths)) == 1, widths
        page.close()
    browser.close()
    server.shutdown()
