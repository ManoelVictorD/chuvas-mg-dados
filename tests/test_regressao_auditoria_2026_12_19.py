"""Regressao da auditoria especializada de 2026-12-19 (AUD-04).

color-contrast no elemento code do rodape (3,99 para 1) e CLS causado
pela remocao do aviso de carregamento em fluxo.
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _luminancia(hexcor):
    canais = [int(hexcor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    canais = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
              for c in canais]
    return 0.2126 * canais[0] + 0.7152 * canais[1] + 0.0722 * canais[2]


def _contraste(a, b):
    l1, l2 = sorted((_luminancia(a), _luminancia(b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def test_color_contrast_cinza_sobre_fundo_do_code_aa():
    css = (RAIZ / "docs" / "styles.css").read_text("utf-8")
    cinza = re.search(r"--cinza:(#[0-9A-Fa-f]{6})", css).group(1)
    fundo_code = re.search(r"code\{background:(#[0-9A-Fa-f]{6})", css).group(1)
    assert _contraste(cinza, fundo_code) >= 4.5
    assert _contraste(cinza, "#F7F3EA") >= 4.5


def test_cls_carregando_fora_do_fluxo():
    css = (RAIZ / "docs" / "styles.css").read_text("utf-8")
    regra = re.search(r"\.carregando\{([^}]*)\}", css).group(1)
    assert "position:fixed" in regra
