"""Gate de mutação (A83): score do mutmut abaixo do break reprova.
Uso: mutmut run && mutmut export-cicd-stats && python scripts/mutacao_gate.py <break>
"""

import json
import sys
from pathlib import Path

break_min = float(sys.argv[1]) if len(sys.argv) > 1 else 40
stats = json.loads(Path("mutants/mutmut-cicd-stats.json").read_text(encoding="utf-8"))
total = stats.get("total", 0)
killed = stats.get("killed", 0)
score = (100.0 * killed / total) if total else 0.0
print(f"mutação: {killed}/{total} mortos = {score:.1f}% (break {break_min}%)")
sys.exit(0 if score >= break_min else 1)
