# Chuvas em MG 2026 — análise de dados

[![CI](https://github.com/ManoelVictorD/chuvas-mg-dados/actions/workflows/ci.yml/badge.svg)](https://github.com/ManoelVictorD/chuvas-mg-dados/actions/workflows/ci.yml)
[![Deploy Pages](https://github.com/ManoelVictorD/chuvas-mg-dados/actions/workflows/pages.yml/badge.svg)](https://github.com/ManoelVictorD/chuvas-mg-dados/actions/workflows/pages.yml)

O período chuvoso de 2026 em Minas Gerais, em números com fonte: a
temporada 2026/2027 desde 1º de outubro de 2026 pelos balanços da Defesa
Civil de Minas Gerais, com acumulados do INMET e das prefeituras, alertas
do CEMADEN e o contexto do desastre da Zona da Mata (fevereiro de 2026).

**Dashboard:** https://manoelvictord.github.io/chuvas-mg-dados/

## Em resumo

- **70 municípios** em situação de emergência no balanço de 11/12/2026 —
  eram 16 em 03/11 (+337,5% em cinco semanas, antes do auge do verão).
- **5 mortes**, cerca de **503 mil pessoas afetadas**, 2,8 mil
  desalojados e 263 desabrigados na temporada até 11/12/2026.
- **Novembro de 2026 foi o mais chuvoso da história de Juiz de Fora**:
  451,8 mm no Bandeirantes, 191,3% da normal climatológica (236,2 mm).
- Contagem passou do dobro da média de novembro já no dia 24
  (571,4 mm contra normal de 236 mm).
- A **Zona da Mata** concentra a emergência (9 dos 28 municípios de
  18/11) — a mesma região do desastre de fevereiro de 2026, que deixou
  73 mortes e fez da temporada 2025/2026 a mais letal em MG desde 2006
  (90 mortes).

## A regra deste projeto

Só entra como fato o que tem **fonte citada** em `data/raw/fontes.csv`
(URL + data de acesso). Quando as fontes divergem — e elas divergem:
afetados de 01/12 (cerca de 11 mil) contra 289 mil em 18/11 e cerca de
500 mil em 07/12; 56 vs 52 municípios no mesmo balanço; desabrigados
267 → 263 — a divergência fica registrada em `data/raw/a_verificar.csv`
e **fora da vitrine como fato**. O dashboard esconde o ponto divergente
do gráfico até o leitor pedir para ver.

Valores aproximados dos balanços oficiais são transcritos como
publicados (“2,8 mil desalojados” = 2800, marcado como aproximado).
Campo vazio significa “não publicado naquele balanço” — nunca zero
inventado.

## Fontes

Defesa Civil de Minas Gerais (balanços da temporada), INMET (boletins
do 5º Distrito e avisos de tempestade), CEMADEN/MCTI (previsão de riscos
geo-hidrológicos e pluviômetros), prefeituras de Juiz de Fora, Contagem
e Poços de Caldas e Defesa Civil de Belo Horizonte. Registro completo
em [`data/raw/fontes.csv`](data/raw/fontes.csv); metodologia em
[`docs/metodologia.html`](docs/metodologia.html) e arquitetura em
[`docs/architecture.md`](docs/architecture.md).

## Como reproduzir

Requer Python 3.12.

```bash
pip install -r requirements-dev.txt
python scripts/build_dataset.py   # valida + DuckDB + métricas
python scripts/analyze.py         # DuckDB x Polars: os motores concordam?
python scripts/render_report.py   # report/index.html
python scripts/render_dashboard.py # docs/data-metricas.js + docs/data-listas.js
python -m pytest -q               # 26 testes
```

Notebook reproduzível: [`notebooks/chuvas-mg-2026.ipynb`](notebooks/chuvas-mg-2026.ipynb)
(executado do zero; regenere com `python scripts/make_notebook.py` e
`jupyter nbconvert --to notebook --execute --inplace`).

## Estrutura

```
data/raw/        Bronze — CSVs transcritos das fontes + manifesto + a_verificar
data/processed/  Silver/Gold — DuckDB, metricas.json e séries (gerados)
src/             validação, build, métricas, gráficos SVG, relatório
scripts/         build, cross-engine, renders, notebook
notebooks/       análise executável
report/          relatório HTML (zero script)
docs/            dashboard do GitHub Pages (HTML/CSS/JS puros)
tests/           26 testes (validação, métricas, build, dashboard, relatório, notebook)
```

## O que este projeto NÃO faz

- Não é sistema de alerta: para emergência, ligue 199 (Defesa Civil) ou
  193 (Corpo de Bombeiros). Alertas oficiais são do INMET, do CEMADEN e
  da Defesa Civil.
- Não prevê chuva nem risco: é análise do que já foi registrado.
- Não estima dano nem custo: decreto de emergência mede dano registrado
  e decisão administrativa, não volume de chuva.
- A temporada vai até 31/03/2027: este dataset é uma fotografia de
  12/12/2026, não o balanço final.

## Segurança

Dados públicos, sem back-end, sem conta, sem dado pessoal, sem analytics
e sem requisição externa no site. CI com Gitleaks (histórico completo +
trava de configuração), TruffleHog com verificação de validade,
pip-audit, CodeQL (security-extended), dependency review, zizmor,
actions.lock, Socket.dev, SBOM CycloneDX, OSSF Scorecard e ZAP DAST
contra o site publicado. Detalhes em [`SECURITY.md`](SECURITY.md) e
[`THREAT-MODEL.md`](THREAT-MODEL.md).

Canary token (tripwire de detecção, baseline A49): PLANTADA 12/12/2026 — https://canarytokens.com/tags/iju44lhvh4i074nu7ax34n1zo/index.html — se alguém acessar essa URL, um alerta vai para o e-mail de monitoramento. Nunca acesse a URL plantada.

## Licença

MIT — ver [`LICENSE`](LICENSE). Os dados pertencem às fontes citadas;
este repositório organiza, valida e analisa.


Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).

## Como usar

```bash
python3 -m pip install -r requirements.txt  # quando houver
```

Testes: rode a suíte do repositório antes de qualquer mudança (comando no `package.json`/CI). Contribuição: veja `CONTRIBUTING.md`.
