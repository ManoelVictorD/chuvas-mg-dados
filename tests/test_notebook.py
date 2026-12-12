import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_notebook_valido_e_executado():
    nb = json.loads((ROOT / "notebooks" / "chuvas-mg-2026.ipynb").read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    codigos = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert len(codigos) >= 6
    for celula in codigos:
        assert celula["outputs"], "célula de código sem saída — notebook não executado"
        for saida in celula["outputs"]:
            assert saida.get("output_type") != "error", saida
