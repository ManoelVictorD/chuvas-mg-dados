# Matriz de camadas de testes — chuvas-mg-dados (baseline A65, regra 36)

Auditoria quíntupla 14/12/2026. Todas as camadas da matriz canônica
(`matriz-camadas-testes.md`) consideradas: evidência automatizada, ou N/A
justificado por superfície inexistente (nunca por improbabilidade), ou GAP
nomeado com dono e prazo. Camada com GAP não é conformidade declarada.

| Camada | Estado | Evidência / motivo do N/A / GAP |
|---|---|---|
| Unidade | evidência | suíte em tests/conftest.py (+9 arquivos) rodando no CI |
| Componente | evidência | testes de componente/módulo na suíte do CI |
| Integração | evidência | testes de integração/fluxo na suíte do CI |
| Contrato/API | N/A | sem API pública nem servidor MCP |
| Sistema | evidência | fluxo completo exercitado pela suíte + demo publicada |
| E2E/UI | evidência | navegador real no CI (console silencioso A39/E2E) |
| Acessibilidade | evidência | axe-core 4.14.1 + jsdom 27.4.0 no job `axe-elevacao` do CI (`node scripts/axe-check.mjs`, 0 critical/serious) + a11y estática em tests/test_elevacao.py |
| Visual/regressão | evidência | step Regressão visual 3 viewports + estados (A85/A94/A95) no job console-check de .github/workflows/ci.yml (check Console silencioso (A39) success no HEAD conferido em 2026-12-22) roda scripts/visual_regression.py, que compara o screenshot por blocos de pixels de 16px com tests/visual-baselines/desktop.png, tablet.png e mobile.png, teto de divergência de 3% no script; snapshot estrutural versionado segue como complemento |
| Performance | evidência | orçamento de bytes do dashboard (≤23443) em tests/test_elevacao.py (ratchet +15% sobre o medido) |
| Carga | N/A | sem servidor sob carga de terceiros (estático/local) |
| Estresse | N/A | sem servidor sob carga de terceiros (estático/local) |
| Soak | N/A | sem servidor sob carga de terceiros (estático/local) |
| Spike | N/A | sem servidor sob carga de terceiros (estático/local) |
| Segurança SAST | evidência | CodeQL/Semgrep bloqueante no CI (A3/A19) |
| Segurança DAST | evidência | OWASP ZAP baseline no CI (A43) |
| Segurança IAST | N/A | sem runtime instrumentável em produção (sem servidor hospedado próprio) |
| SCA | evidência | SCA + Dependabot + SBOM no CI (A2/A25) |
| Secret scan | evidência | Gitleaks + TruffleHog bloqueantes (A1/A42/A51) |
| Fuzz | evidência | fuzz de parsers/entradas no CI (A46) |
| Pentest | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: pentest de superfície: CSP, sinks (eval/innerHTML), noopener, sub-recurso http e segredo em código |
| Mutação | evidência | mutmut 3.10.0 em src/chuvas_mg_dados/metrics.py (workflow mutacao.yml semanal + manual, `mutmut run`) |
| Property-based | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: propriedades com semente fixa: invariantes de dados, links internos, ids únicos e roundtrip de formatação pt-BR |
| Snapshot | evidência | snapshot estrutural da página versionado e conferido na suíte (tests/snapshot_estrutura.json) |
| Compatibilidade | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: versão declarada (engines/requires-python) conferida contra a versão que o CI realmente executa |
| Dispositivo | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: viewport, breakpoints/fluid no CSS e alvo de toque da página principal |
| Responsivo | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: viewport, breakpoints/fluid no CSS e alvo de toque da página principal |
| Offline/PWA | evidência | service worker/manifest testados |
| Migração/dados | N/A | sem banco, sem estado persistido e sem dataset versionado: nada a migrar; entrada é validada na borda a cada uso |
| Backup/restore | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: roundtrip exportar/importar do estado (serializar, apagar, restaurar e conferir) |
| Caos/resiliência | evidência | timeout/retry/fail-closed testados (A10/A22) |
| Observabilidade | evidência | uptime/health/log sem PII (A11/A28) |
| Aceitação/UAT | evidência | critérios e demo no README; revisão do Manoel pós-publicação |
| Regressão | evidência | suíte completa a cada push/PR no CI |
| Smoke/sanidade | evidência | uptime/smoke pós-deploy (A28) |
| Exploratório | evidência | sessão exploratória da auditoria quíntupla 14/12/2026 (frentes 1–5, cético A54) |
| i18n | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: locale pt-BR (moeda/data/fuso America/Sao_Paulo), lang e charset da página |
| Usabilidade | evidência | interface demo testável (regra 20) |
| Conformidade LGPD | evidência | THREAT-MODEL + minimização (B7/catálogo linha 29) |
| Firmware/HIL | N/A | sem firmware/hardware |

GAPs abertos nesta data: nenhum (resolução ESP-14 2026-12-21; ver seção abaixo).

Correção A65 (auditoria quíntupla 15/12/2026): rebaixadas de evidência/N/A para GAP nomeado (dono Pôti, prazo 2026-12-21) por falta de artefato localizável: Visual/regressão, Performance, Compatibilidade, Backup/restore. GAP não é conformidade.


## Elevação onda 1 — 16/12/2026

- Coverage: coverage.py 7.18.0 no CI (`python -m coverage run -m pytest -q && python -m coverage report`),
  medido 90% em src/chuvas_mg_dados, threshold ratchet 90% (= medido, A82) em
  pyproject `[tool.coverage.report] fail_under` (meta ≥90 em subida).
- Frescor: `gerado_em` em data/processed/metricas.json com validade de 45 dias
  conferida em tests/test_elevacao.py — CI falha quando vence.
- innerHTML: ocorrências confirmadas com `esc()` em todo dado interpolado;
  prova executável de payload no job axe; guarda estática na suíte.
- Restante honesto atualizado em 2026-12-22 (frente C1 visual): o texto anterior contradizia a tabela. Screenshot de navegador tem gate pixel real citado na linha Visual/regressão. Pentest, dispositivo, responsivo e i18n constam como evidência nas linhas próprias, sem GAP aberto nesta matriz.

Correção auditoria quíntupla 17/12/2026 (frente D): monolito dividido —
`docs/data.js` (915 linhas) virou `docs/data-metricas.js` (429) +
`docs/data-listas.js` (488) gerados por `scripts/render_dashboard.py`,
`window.DADOS` final idêntico; regressão visual real
`scripts/visual_regression.py` (screenshot desktop/tablet/mobile, diff de
blocos contra `tests/visual-baselines/`, job console-check do CI) que
achou e corrigiu overflow horizontal mobile de 333px (tabela rola dentro
do card); estados carregando/vazio/erro exercitados no navegador pelo
mesmo script e travados em `tests/test_estados_ui.py`. Screenshots
olhados: sem sobreposição/corte após a correção.

## Resolução ESP-14 QA — 2026-12-21 (ordem do Manoel: tudo integral)

Linhas GAP fechadas nesta passada: 8 (7 com teste novo executando no CI, 0 com evidência real já existente citada na linha, 1 N/A justificado por superfície inexistente). Nenhuma linha virou evidência sem teste executando ou artefato/job citado.
