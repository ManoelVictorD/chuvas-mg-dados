# Arquitetura — chuvas-mg-dados

Análise de dados pública e reproduzível do período chuvoso em Minas
Gerais em 2026 (temporada 2026/2027 + contexto de fevereiro/2026).
Stack enxuta: **DuckDB + Polars + Jupyter + GitHub Pages**.

## Camadas (medallion)

```
data/raw/                     Bronze — transcrições fiéis das fontes, versionadas
  balancos.csv                7 balanços da Defesa Civil MG (03/11–11/12/2026)
  mortes.csv                  as 5 mortes da temporada, com circunstância
  municipios_emergencia.csv   os 28 municípios de 18/11/2026, por região
  chuvas_mensais.csv          acumulados INMET/prefeituras vs normal
  eventos_extremos.csv        temporais extremos registrados
  comparativo_anos.csv        emergência em nov/2024, nov/2025 e dez/2026
  alertas.csv                 avisos INMET, CEMADEN e Defesa Civil
  temporada_anterior.csv      desastre da Zona da Mata (fev/2026)
  a_verificar.csv             divergências e números sem confirmação (NÃO é fato)
  fontes.csv                  registro de fontes com URL e data de acesso
  manifest.json               linhas por arquivo + regras do dataset

data/processed/               Silver/Gold — gerados pelo build (determinístico)
  chuvas.duckdb               tabelas + views (evolução, região, chuva vs normal)
  metricas.json               métricas que alimentam relatório e dashboard
  serie_balancos.csv / chuvas_mensais.csv   séries ordenadas

src/chuvas_mg_dados/          código da análise (testado)
  validate.py                 contrato dos dados brutos (falha fechada)
  build.py                    Bronze → Silver → Gold
  metrics.py                  métricas (nunca digitadas, sempre calculadas)
  charts.py                   gráficos SVG puros (sem CDN, sem JS)
  report.py                   relatório HTML (zero <script>)

scripts/                      orquestração (cada um roda sozinho)
  build_dataset.py            valida + constrói DuckDB + métricas
  analyze.py                  mesmas agregações em DuckDB e Polars, comparadas
  render_report.py            report/index.html
  render_dashboard.py         docs/data-metricas.js + docs/data-listas.js (dados do dashboard)
  make_notebook.py            gera o notebook (fonte única de verdade)

notebooks/                    análise executável (nbconvert --execute)
report/index.html             relatório HTML (zero script, CSP via meta)
docs/                         dashboard no GitHub Pages (HTML/CSS/JS puros)
```

## Fluxo

```
fontes públicas → transcrição → data/raw/*.csv (Bronze)
  → validate.py (contrato, falha fechada)
  → DuckDB + Polars (Silver/Gold, cross-engine conferido)
  → metricas.json (Gold)
  → report/index.html + docs/data-metricas.js + docs/data-listas.js + notebook executado
  → GitHub Pages (docs/)
```

## Decisões

- **Nada inventado:** número sem fonte pública vai para `a_verificar.csv`
  e não entra em gráfico, tabela ou texto como fato.
- **Divergência registrada, nunca ajustada:** afetados de 01/12 (cerca de
  11 mil) contra 289 mil (18/11) e cerca de 500 mil (07/12); 56 vs 52
  municípios em 01/12; desabrigados 267 → 263. O projeto mostra a
  divergência como achado, e o dashboard esconde o ponto divergente até o
  leitor pedir para ver.
- **Campo vazio ≠ zero:** balanço que não publicou o campo fica vazio.
- **Dois motores:** DuckDB (SQL) e Polars calculam as mesmas agregações;
  `analyze.py` falha se discordarem.
- **Zero dependência externa no site:** gráficos em SVG gerados em
  Python (relatório) ou em JS puro (dashboard); nenhuma biblioteca de
  CDN — sem SRI para gerenciar e sem requisição que possa vazar.
- **Determinístico:** o build gera os mesmos arquivos byte a byte; o CI
  reconstrói tudo e compara o `metricas.json` commitado com o recalculado.
- **Identidade visual própria:** papel de caderno de campo `#F7F3EA`,
  verde-serra `#166534`/`#14532D` e vermelho-tijolo `#B91C1C`, tipografia
  serifada. Nunca a paleta da Armadaine, nunca a do projeto irmão.

## Segurança

Ver `THREAT-MODEL.md` e `SECURITY.md`. Resumo: repositório de dados
públicos, sem back-end, sem dado de usuário, sem segredo; CI com
Gitleaks (histórico completo + trava A51), TruffleHog com verificação de
validade, pip-audit, CodeQL (security-extended), dependency review,
zizmor, actions.lock, Socket.dev e ZAP DAST contra o Pages.
