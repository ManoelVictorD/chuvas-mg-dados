"""Regressão visual + QA 3 viewports + estados (A85/A94/A95).

Screenshot real (desktop 1440x900, tablet 768x1024, mobile 390x844) do
dashboard servido localmente, comparado por diff de blocos de 16px contra
baseline versionada em tests/visual-baselines/. Overflow horizontal, tela
não montada, console com mensagem ou divergência acima do limiar
reprovam (exit 1). Também exercita os estados no navegador: carregando
sai após o render, filtro vazio mostra mensagem com próxima ação e erro
de dados (scripts de dados bloqueados) mostra mensagem de erro.

Uso: python scripts/visual_regression.py [--update-baselines]
Baseline só atualiza com --update-baselines após revisão visual.
"""

from __future__ import annotations

import functools
import http.server
import os
import struct
import sys
import threading
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINES = ROOT / "tests" / "visual-baselines"
ACTUAL = ROOT / "visual-actual"  # artefato do CI p/ revisar baseline no runner
VIEWPORTS = [("desktop", 1440, 900), ("tablet", 768, 1024), ("mobile", 390, 844)]
BLOCO = 16
LIMIAR_BLOCO = 18
MAX_DIVERGENTE = 0.03


def decode_png(buf: bytes):
    """PNG 8-bit tipos 2/6 sem interlace -> (w, h, RGBA bytes). Sem dependência."""
    assert buf[:8] == b"\x89PNG\r\n\x1a\n", "não é PNG"
    off, width, height, color_type, bit_depth = 8, 0, 0, 6, 8
    idat = []
    while off < len(buf):
        (length,) = struct.unpack(">I", buf[off : off + 4])
        tipo = buf[off + 4 : off + 8]
        dados = buf[off + 8 : off + 8 + length]
        if tipo == b"IHDR":
            width, height = struct.unpack(">II", dados[:8])
            bit_depth, color_type = dados[8], dados[9]
            assert dados[12] == 0, "PNG interlaçado não suportado"
        elif tipo == b"IDAT":
            idat.append(dados)
        elif tipo == b"IEND":
            break
        off += 12 + length
    assert bit_depth == 8 and color_type in (2, 6), (bit_depth, color_type)
    canais = 4 if color_type == 6 else 3
    bruto = zlib.decompress(b"".join(idat))
    stride = width * canais
    pixels = bytearray(width * height * 4)
    anterior = bytearray(stride)
    pos = 0
    for y in range(height):
        filtro = bruto[pos]
        pos += 1
        linha = bytearray(bruto[pos : pos + stride])
        pos += stride
        for i in range(stride):
            a = linha[i - canais] if i >= canais else 0
            b = anterior[i]
            c = anterior[i - canais] if i >= canais else 0
            v = linha[i]
            if filtro == 1:
                v += a
            elif filtro == 2:
                v += b
            elif filtro == 3:
                v += (a + b) >> 1
            elif filtro == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                v += a if pa <= pb and pa <= pc else (b if pb <= pc else c)
            elif filtro != 0:
                raise AssertionError(f"filtro PNG {filtro} desconhecido")
            linha[i] = v & 0xFF
        anterior = linha
        for x in range(width):
            s, d = x * canais, (y * width + x) * 4
            pixels[d : d + 3] = linha[s : s + 3]
            pixels[d + 3] = linha[s + 3] if canais == 4 else 255
    return width, height, bytes(pixels)


def diff_blocos(atual, baseline) -> float:
    if atual[:2] != baseline[:2]:
        return 1.0
    width, height, pa = atual
    pb = baseline[2]
    divergentes = total = 0
    for by in range(0, height, BLOCO):
        for bx in range(0, width, BLOCO):
            total += 1
            soma = n = 0
            for y in range(by, min(by + BLOCO, height), 2):
                for x in range(bx, min(bx + BLOCO, width), 2):
                    i = (y * width + x) * 4
                    soma += (
                        abs(pa[i] - pb[i]) + abs(pa[i + 1] - pb[i + 1]) + abs(pa[i + 2] - pb[i + 2])
                    )
                    n += 1
            if soma / (n * 3) > LIMIAR_BLOCO:
                divergentes += 1
    return divergentes / total


def main() -> int:
    atualizar = "--update-baselines" in sys.argv
    from playwright.sync_api import sync_playwright

    class Silencioso(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):  # sem ruído no CI
            pass

    handler = functools.partial(Silencioso, directory=str(ROOT / "docs"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    falhas = []
    BASELINES.mkdir(parents=True, exist_ok=True)
    ACTUAL.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                executable_path=os.environ.get("CHROMIUM_EXECUTABLE") or None, args=["--no-sandbox"]
            )
            for nome, width, height in VIEWPORTS:
                contexto = browser.new_context(
                    viewport={"width": width, "height": height},
                    bypass_csp=True,
                    reduced_motion="reduce",
                )
                page = contexto.new_page()
                mensagens = []
                page.on(
                    "console",
                    lambda m, mensagens=mensagens: mensagens.append(f"{m.type}: {m.text}"),
                )
                page.on(
                    "pageerror", lambda e, mensagens=mensagens: mensagens.append(f"pageerror: {e}")
                )
                page.goto(url, wait_until="load", timeout=30000)
                page.add_style_tag(content="*{animation:none!important;transition:none!important}")
                page.wait_for_timeout(700)
                qa = page.evaluate("""() => ({
                    overflow: document.documentElement.scrollWidth - window.innerWidth,
                    h1: document.querySelectorAll('h1').length,
                    carregando: !!document.getElementById('carregando'),
                })""")
                shot = page.screenshot(type="png")
                if qa["overflow"] > 1:
                    falhas.append(f"{nome}: overflow horizontal de {qa['overflow']}px")
                if qa["h1"] == 0:
                    falhas.append(f"{nome}: tela não montou (sem h1)")
                if qa["carregando"]:
                    falhas.append(f"{nome}: estado carregando não saiu após o render")
                if mensagens:
                    falhas.append(f"{nome}: console não silencioso: {' | '.join(mensagens)}")
                (ACTUAL / f"{nome}.png").write_bytes(shot)
                baseline = BASELINES / f"{nome}.png"
                if atualizar:
                    baseline.write_bytes(shot)
                    print(
                        f"{nome} {width}x{height}: baseline gravada ({len(shot)} bytes), overflow={qa['overflow']}px"
                    )
                elif not baseline.exists():
                    falhas.append(f"{nome}: baseline ausente em tests/visual-baselines/{nome}.png")
                else:
                    divergencia = diff_blocos(decode_png(shot), decode_png(baseline.read_bytes()))
                    print(
                        f"{nome} {width}x{height}: diff vs baseline = {divergencia * 100:.2f}% de blocos (máx {MAX_DIVERGENTE * 100:.0f}%), overflow={qa['overflow']}px"
                    )
                    if divergencia > MAX_DIVERGENTE:
                        falhas.append(
                            f"{nome}: regressão visual — {divergencia * 100:.2f}% de blocos divergem da baseline"
                        )
                # Estados (desktop): vazio e erro exercitados de verdade.
                if nome == "desktop":
                    page.evaluate("""() => {
                        const sel = document.getElementById('filtro-regiao');
                        const op = document.createElement('option');
                        op.value = 'Região Inexistente'; op.textContent = 'Região Inexistente';
                        sel.appendChild(op); sel.value = 'Região Inexistente';
                        sel.dispatchEvent(new Event('change'));
                    }""")
                    vazio = page.inner_text("#tabela-municipios tbody")
                    if "Nenhum município" not in vazio:
                        falhas.append(f"estado vazio sem mensagem: {vazio!r}")
                    pagina_erro = contexto.new_page()
                    import re as _re

                    pagina_erro.route(
                        _re.compile(r"data-(metricas|listas)\.js"), lambda rota: rota.abort()
                    )
                    pagina_erro.goto(url, wait_until="load", timeout=30000)
                    pagina_erro.wait_for_timeout(400)
                    erro = pagina_erro.inner_text("#carregando")
                    if "Erro ao carregar" not in erro:
                        falhas.append(f"estado erro sem mensagem: {erro!r}")
                contexto.close()
            browser.close()
    finally:
        server.shutdown()
    if falhas:
        print("FALHOU:\n- " + "\n- ".join(falhas), file=sys.stderr)
        return 1
    print(
        "OK: regressão visual nos 3 viewports (desktop/tablet/mobile), estados carregando/vazio/erro e console silencioso."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
