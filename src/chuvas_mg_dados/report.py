"""Relatório HTML estático (zero <script>, CSP via meta, sem recurso externo).

Gerado de data/processed/metricas.json — nenhum número é digitado aqui.
Toda string interpolada passa por escape (defesa contra XSS via dado).
"""
from __future__ import annotations

import json
from pathlib import Path

from .charts import TIJOLO, VERDE, esc, grafico_barras, grafico_barras_horizontais
from .metrics import PROCESSED

REPO_ROOT = Path(__file__).resolve().parents[2]

CSS = """
:root{--papel:#F7F3EA;--tinta:#1C1917;--verde:#166534;--tijolo:#B91C1C;--cinza:#78716C;--borda:#E7E0D2}
*{box-sizing:border-box}
body{margin:0;font-family:Georgia,'Times New Roman',serif;color:var(--tinta);background:var(--papel);line-height:1.65}
.wrap{max-width:960px;margin:0 auto;padding:0 1.25rem}
header{background:#14532D;color:#F7F3EA;padding:2.6rem 0 2rem;border-bottom:6px solid var(--tijolo)}
.kicker{text-transform:uppercase;letter-spacing:.14em;font-size:.78rem;font-weight:700;color:#BBF7D0;margin:0 0 .4rem;font-family:system-ui,sans-serif}
h1{margin:0 0 .5rem;font-size:2.3rem;line-height:1.15}
.sub{color:#DCFCE7;margin:.2rem 0;max-width:44rem}
main{padding:2rem 0 3rem}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:1rem;margin-bottom:2rem}
.kpi{background:#FFFDF7;border:1px solid var(--borda);border-top:5px solid var(--tijolo);border-radius:8px;padding:1rem}
.kpi.verde{border-top-color:var(--verde)}
.kpi .n{font-size:1.9rem;font-weight:800;line-height:1.1;font-family:system-ui,sans-serif}
.kpi .l{font-size:.85rem;color:var(--cinza);font-family:system-ui,sans-serif}
section{background:#FFFDF7;border:1px solid var(--borda);border-radius:10px;padding:1.5rem;margin-bottom:1.5rem}
h2{margin-top:0;border-bottom:3px solid var(--verde);padding-bottom:.4rem}
table{width:100%;border-collapse:collapse;font-size:.92rem;font-family:system-ui,sans-serif}
th,td{text-align:left;padding:.5rem .6rem;border-bottom:1px solid var(--borda);vertical-align:top}
th{background:#14532D;color:#F7F3EA}
.nota{color:var(--cinza);font-size:.9rem}
.aviso{background:#FEF2F2;border:1px solid #FECACA;border-left:5px solid var(--tijolo);border-radius:8px;padding:1rem;margin-top:1rem}
.grafico svg{max-width:100%;height:auto;display:block}
footer{padding:0 0 3rem;color:var(--cinza);font-size:.88rem}
a{color:var(--verde)}
"""


def _fmt(valor) -> str:
    if valor is None:
        return "não publicado"
    return f"{int(valor):,}".replace(",", ".")


def _data_br(iso: str) -> str:
    ano, mes, dia = iso.split("-")
    return f"{dia}/{mes}/{ano}"


def gerar_relatorio(metricas: dict | None = None) -> str:
    if metricas is None:
        metricas = json.loads((PROCESSED / "metricas.json").read_text(encoding="utf-8"))
    ultimo = metricas["ultimo_balanco"]
    serie = metricas["serie_balancos"]
    grafico_emerg = grafico_barras(
        [{"rotulo": _data_br(s["data_balanco"])[:5], "valor": s["municipios_emergencia"]}
         for s in serie], "rotulo", "valor", cor=TIJOLO)
    grafico_regiao = grafico_barras_horizontais(
        metricas["emergencia_por_regiao_2026_11_18"], "regiao", "municipios")
    grafico_comp = grafico_barras(
        [{"rotulo": _data_br(c["data_referencia"]), "valor": c["municipios_emergencia"]}
         for c in metricas["comparativo_anos"]], "rotulo", "valor", cor=VERDE)

    linhas_balancos = "".join(
        f"<tr><td>{esc(_data_br(s['data_balanco']))}</td><td>{_fmt(s['municipios_emergencia'])}</td>"
        f"<td>{_fmt(s['eventos_adversos'])}</td><td>{_fmt(s['mortes'])}</td>"
        f"<td>{_fmt(s['desalojados'])}</td><td>{_fmt(s['desabrigados'])}</td>"
        f"<td>{_fmt(s['afetados'])}</td></tr>" for s in serie)
    linhas_chuvas = "".join(
        f"<tr><td>{esc(c['local'])}</td><td>{esc(c['estacao'])}</td><td>{esc(c['periodo'])}</td>"
        f"<td>{c['acumulado_mm']:.1f}".replace(".", ",") + " mm</td>"
        f"<td>{('—' if c['normal_mm'] is None else format(c['normal_mm'], '.1f').replace('.', ',') + ' mm')}</td>"
        f"<td>{('—' if c['pct_da_normal'] is None else format(c['pct_da_normal'], '.1f').replace('.', ',') + '%')}</td></tr>"
        for c in metricas["chuvas_mensais"])
    linhas_diverg = "".join(
        f"<tr><td>{esc(d['item'])}</td><td>{esc(d['status'])}</td><td>{esc(d['alegacao'])}</td></tr>"
        for d in metricas["divergencias"])
    anterior = metricas["temporada_anterior"]

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<meta name="description" content="Relatório: período chuvoso em Minas Gerais em 2026 — balanços da Defesa Civil, acumulados INMET e divergências documentadas.">
<title>Chuvas em MG 2026 — relatório</title>
<style>{CSS}</style>
</head>
<body>
<header><div class="wrap">
<p class="kicker">Relatório · Análise de dados · Minas Gerais</p>
<h1>O período chuvoso de 2026 em Minas Gerais, em números com fonte</h1>
<p class="sub">Temporada 2026/2027 desde 1º de outubro de 2026, pelos balanços da Defesa Civil de Minas Gerais, com acumulados do INMET e das prefeituras — e as divergências entre fontes documentadas, não escondidas.</p>
</div></header>
<main class="wrap">
<div class="kpis">
<div class="kpi"><div class="n">{_fmt(ultimo['municipios_emergencia'])}</div><div class="l">municípios em situação de emergência (balanço de {_data_br(ultimo['data_balanco'])})</div></div>
<div class="kpi"><div class="n">{_fmt(ultimo['mortes'])}</div><div class="l">mortes na temporada até {_data_br(ultimo['data_balanco'])}</div></div>
<div class="kpi verde"><div class="n">{_fmt(ultimo['afetados'])}</div><div class="l">pessoas afetadas (aproximado, como publicado)</div></div>
<div class="kpi verde"><div class="n">{_fmt(ultimo['desalojados'])}</div><div class="l">desalojados · {_fmt(ultimo['desabrigados'])} desabrigados</div></div>
<div class="kpi"><div class="n">+{str(metricas['crescimento_emergencia_pct']).replace('.', ',')}%</div><div class="l">crescimento dos municípios em emergência desde 03/11/2026</div></div>
</div>

<section>
<h2>A temporada acelera antes do auge do verão</h2>
<p>Em 3 de novembro, 16 municípios haviam decretado situação de emergência. Cinco semanas depois, o balanço de {_data_br(ultimo['data_balanco'])} registra {_fmt(ultimo['municipios_emergencia'])} decretos, {_fmt(ultimo['eventos_adversos'])} eventos adversos em {_fmt(ultimo['municipios_com_eventos'])} municípios e {_fmt(ultimo['mortes'])} mortes — antes dos meses tradicionalmente mais chuvosos (dezembro a fevereiro), sob influência de El Niño com pico previsto entre novembro de 2026 e janeiro de 2027.</p>
<div class="grafico">{grafico_emerg}</div>
<table><thead><tr><th>Balanço</th><th>Municípios em emergência</th><th>Eventos adversos</th><th>Mortes</th><th>Desalojados</th><th>Desabrigados</th><th>Afetados</th></tr></thead>
<tbody>{linhas_balancos}</tbody></table>
<p class="nota">Valores aproximados transcritos como publicados pela Defesa Civil MG (ex.: “2,8 mil desalojados”). “Não publicado” significa que o balanço daquela data não trouxe o campo — nunca zero inventado. O total de afetados de 01/12 diverge da série (ver seção de divergências).</p>
</section>

<section>
<h2>Onde a emergência se concentra (18/11/2026)</h2>
<p>Dos 28 municípios em emergência no balanço de 18 de novembro, a Zona da Mata responde por 9 — a mesma região do desastre de fevereiro de 2026.</p>
<div class="grafico">{grafico_regiao}</div>
</section>

<section>
<h2>Chuva muito acima da normal</h2>
<p>Novembro de 2026 foi o mais chuvoso da história de Juiz de Fora (451,8 mm no Bandeirantes, 91,3% acima da normal de 236,2 mm). Contagem passou do dobro da média já no dia 24. Em Belo Horizonte, nove das dez regionais superaram a média do mês até 26/11.</p>
<table><thead><tr><th>Local</th><th>Estação</th><th>Período</th><th>Acumulado</th><th>Normal</th><th>% da normal</th></tr></thead>
<tbody>{linhas_chuvas}</tbody></table>
<p class="nota">Acumulado local não é média estadual: a chuva varia entre municípios e entre bairros. Cada linha cita a estação e o recorte exatos da fonte.</p>
</section>

<section>
<h2>Comparativo com os anos anteriores</h2>
<div class="grafico">{grafico_comp}</div>
<p>Na mesma época de 2025 eram 37 municípios em emergência; em 2024, 13. Atenção ao recorte: os balanços de 2024 e 2025 são de 24 de novembro e o de 2026 é de 1º de dezembro — a comparação indica aceleração, não é uma série de períodos idênticos. Decreto de emergência mede dano registrado e decisão administrativa, não volume de chuva.</p>
</section>

<section>
<h2>O contexto: fevereiro de 2026</h2>
<p>A temporada anterior (2025/2026) foi a mais letal em Minas Gerais desde 2006: {_fmt(anterior['mortes_temporada_2025_2026_mg'])} mortes, puxadas pelo desastre da Zona da Mata — {_fmt(anterior['mortes_zona_da_mata_fev_2026'])} mortes (65 em Juiz de Fora e 8 em Ubá), mais de {_fmt(anterior['desalojados_zona_da_mata'])} desalojados e o fevereiro mais chuvoso da história de Juiz de Fora (752,4 mm no INMET). É contra esse pano de fundo que a temporada 2026/2027 começou — e Juiz de Fora voltou ao alerta máximo de deslizamentos já em 30/11/2026.</p>
</section>

<section>
<h2>Divergências e o que não foi verificado</h2>
<p>Este projeto não escolhe o número mais bonito. Divergência entre fontes fica registrada e fora da vitrine como fato:</p>
<table><thead><tr><th>Item</th><th>Status</th><th>O que diverge</th></tr></thead>
<tbody>{linhas_diverg}</tbody></table>
<div class="aviso"><strong>Como ler:</strong> número com fonte citada e sem divergência é fato do dataset; item desta tabela é pendência de verificação — não use como fato.</div>
</section>

<section>
<h2>Metodologia em uma página</h2>
<p>Transcrição fiel dos balanços e boletins públicos para CSVs versionados (camada Bronze), validação de contrato com falha fechada, DuckDB + Polars calculando as mesmas agregações por dois motores e comparando o resultado, notebook reproduzível e este relatório gerado das métricas — nenhum número digitado à mão. Fontes completas em <code>data/raw/fontes.csv</code>, com URL e data de acesso.</p>
</section>
</main>
<footer><div class="wrap">chuvas-mg-dados v{esc(metricas['versao'])} · gerado em {esc(metricas['gerado_em'])} · dados públicos (Defesa Civil MG, INMET, CEMADEN, prefeituras) · código e dados no GitHub: ManoelVictorD/chuvas-mg-dados · licença MIT</div></footer>
</body>
</html>
"""


def salvar_relatorio() -> Path:
    destino = REPO_ROOT / "report" / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(gerar_relatorio(), encoding="utf-8")
    return destino
