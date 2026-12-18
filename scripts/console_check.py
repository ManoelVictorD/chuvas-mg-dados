"""Verificação do console silencioso no dashboard (A39).

Sobe docs/ num servidor HTTP local, abre no Chromium headless via
Playwright e lê o console DE VERDADE: qualquer mensagem, pageerror ou
requisição que falhe reprova o check. O executável vem de
CHROMIUM_EXECUTABLE (ex.: /usr/bin/google-chrome no runner).
"""

from __future__ import annotations

import functools
import http.server
import os
import sys
import threading
from pathlib import Path


def check(url: str) -> list[str]:
    from playwright.sync_api import sync_playwright

    problems: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"))
        page = browser.new_page()
        page.on("console", lambda msg: problems.append(f"console.{msg.type}: {msg.text}"))
        page.on("pageerror", lambda exc: problems.append(f"pageerror: {exc}"))
        page.on("requestfailed", lambda req: problems.append(f"requestfailed: {req.url}"))
        for path in ("index.html", "metodologia.html", "fontes.html"):
            page.goto(url + path, wait_until="networkidle")
            page.wait_for_timeout(400)
        browser.close()
    return problems


def main() -> int:
    docs = Path(__file__).resolve().parent.parent / "docs"
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(docs))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    try:
        problems = check(url)
    finally:
        server.shutdown()
    if problems:
        for p in problems:
            print("ACHADO:", p.replace("\r", " ").replace("\n", " ")[:500], file=sys.stderr)
        print(f"CONSOLE NÃO SILENCIOSO ({len(problems)} mensagens)", file=sys.stderr)
        return 1
    print("console silencioso: 0 mensagens (index + metodologia + fontes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
