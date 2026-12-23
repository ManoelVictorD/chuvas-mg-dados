# Runbook de operacao: chuvas-mg-dados

Superficie operada: analise reproduzivel em Python do periodo chuvoso
em Minas Gerais, fontes Defesa Civil MG, INMET e CEMADEN registradas
em data/raw/manifest.json, processamento com DuckDB e Polars em
src/chuvas_mg_dados/, relatorio em report/index.html e painel no
GitHub Pages alimentado por docs/data-metricas.js e docs/data-listas.js.

## Sintomas

- Numero do painel diferente do relatorio, ou dos dois diferente da
  fonte citada.
- analyze.py acusando divergencia entre DuckDB e Polars.
- Dado novo publicado na fonte e painel mostrando a temporada velha
  como se fosse atual.
- Notebook nao reproduzindo os numeros do relatorio.
- Painel fora do ar ou grafico vazio apos deploy.

## Diagnostico com comandos do repo

```bash
python3 -m pip install -r requirements.txt
python scripts/build_dataset.py
python scripts/analyze.py
python scripts/render_report.py
python scripts/render_dashboard.py
python -m pytest -q
curl -I https://manoelvictord.github.io/chuvas-mg-dados/
```

- Divergencia entre motores: analyze.py e a prova. Se DuckDB e Polars
  discordam, o defeito esta na consulta ou no dado bruto, e nenhum
  numero novo vai ao ar ate os dois concordarem.
- Painel velho: compare data/processed/metricas.json com
  docs/data-metricas.js. Painel atrasado quase sempre e
  render_dashboard.py nao rodado depois do build_dataset.py.
- Fonte suspeita: confira data/raw/manifest.json e os CSV de
  data/raw/ contra a publicacao original. Arquivo em data/processed/
  e saida de pipeline, nunca fonte de verdade.

## Mitigacao

- Dado bruto errado ou novo: corrija somente data/raw/ com a fonte
  registrada no manifest, depois rode a cadeia inteira na ordem:
  build_dataset.py, analyze.py, render_report.py e
  render_dashboard.py. Nunca edite data/processed/, report/ ou os JS
  do painel na mao.
- Metrica errada com dado certo: corrija src/chuvas_mg_dados/metrics.py
  ou validate.py com teste, mantendo a cobertura minima de 90% que o
  pyproject.toml exige.
- Notebook divergente: regenere com python scripts/make_notebook.py e
  execute do zero. Notebook editado na mao nao prova reproducao.
- Fonte fora do ar na coleta: publique a analise com a data da ultima
  coleta declarada. Numero velho sem data e defeito, numero velho com
  data e limitacao declarada.

## Rollback

Volte dado bruto, processado, relatorio e painel juntos para o commit
da tag boa anterior e redeploy no Pages, conforme docs/ROLLBACK.md.
Rollback parcial, so do painel ou so do relatorio, cria dois numeros
publicos diferentes para a mesma chuva: proibido. Depois de voltar,
rode analyze.py e confira um numero conhecido no painel.

## Subida e verificacao de saude

Saude exige pytest verde, analyze.py com os motores concordando,
relatorio e painel gerados da mesma rodada de build_dataset.py,
HTTP 200 no Pages e um numero do painel conferido contra
data/processed/metricas.json. O workflow uptime.yml confere o painel.

## Limiares do SLO

Para o painel de chuvas, docs/SLO.md reserva 1% mensal de erro
das verificacoes de
uptime do painel. Numero errado no ar nao consome orcamento em
silencio: corrige na mesma passada com a cadeia de geracao inteira,
porque painel de chuva errada orienta decisao real em temporada.

## Escalacao e contato

Dono: ManoelVictorD. Numero divergente entra por issue com o template
do repo (SUPPORT.md), citando metrica, valor visto e fonte esperada.
Falha de seguranca segue o relato privado do SECURITY.md.
Registro pos-incidente sem culpa: causa, impacto, correcao e trava no
CHANGELOG na mesma passada.
