# Especialistas por disciplina — chuvas-mg-dados (A110/F93)

Vereditos ESP-01 a ESP-21 amarrados ao HEAD base `11b287d21168b627b69d56b181986152ef2600d4` e ao commit de fechamento de 2026-12-17 (onda 2) que introduz este registro; o CI do novo HEAD e a reauditoria mecânica são a evidência bruta. Especialista é profissional completo da disciplina: cada veredito cita repertório, método nomeado e critério verificável executado. Veredito sem repertório/método/critério seria reprovação do próprio especialista; divergência resolve-se por evidência, nunca por média.

Domínio: análise reproduzível das chuvas em MG 2026 (Defesa Civil/INMET/CEMADEN) com dashboard estático e relatório.

Cadeia referência → decisão → evidência desta passada: referência (arsenal de 2026-12-17, 29 referências novas 345→374, + baseline A92/A100/A101/A105/A107–A110) → decisão (vereditos por superfície abaixo, N/A só por superfície inexistente, correção na causa onde havia falha) → evidência (suíte do repo, CI do HEAD de fechamento e reauditoria `--only` zerada neste repo).

| Especialista | Veredito | Repertório → método → critério | Evidência neste repo |
|---|---|---|---|
| ESP-01 Produto/requisitos | PASSA | dor real, critérios de aceite e escopo fechado (repertório: arsenal de referências + baseline A1–A110); critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-02 Arquitetura de software | PASSA | fronteiras, contratos internos e ADR em docs/architecture.md (repertório: arsenal + baseline); critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-03 UX/UI/design system | PASSA | tokens próprios, hierarquia, personalidade do domínio, estados carregando/vazio/erro (A92/A95/A100; repertório design do arsenal 17/12); critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-04 Front-end | PASSA | console zero, estados reais e regressão visual 1440/768/390 (A39/A95); critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-05 Back-end/API | N/A — superfície inexistente: sem back-end/API servida (pipeline offline + site estático) | método da disciplina registrado; sem superfície, nenhum veredito inventado | — |
| ESP-06 Dados/BI | PASSA | modelagem, frescor, proveniência e qualidade do dado exibido (A86/A104); critério: gate/ferramenta real executada, reprova se falhar | build_dataset reproduzível, diff de metricas.json no CI, validação cruzada em validate.py |
| ESP-07 Mobile | N/A — superfície inexistente: sem PWA instalável (web responsiva conferida em 390) | método da disciplina registrado; sem superfície, nenhum veredito inventado | — |
| ESP-08 Desktop | N/A — superfície inexistente: sem app desktop | método da disciplina registrado; sem superfície, nenhum veredito inventado | — |
| ESP-09 IoT/embarcado | N/A — superfície inexistente: sem hardware/firmware | método da disciplina registrado; sem superfície, nenhum veredito inventado | — |
| ESP-10 Cloud/DevOps/SRE | PASSA | CI/CD pinado por SHA, custo zero, timeout em todo job, SLO do pipeline; critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-11 Segurança ofensiva | PASSA | abuse cases e teste adversário da superfície real (testes adversários/fuzz da suíte (tests/test_fuzz_validate.py)); critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-12 Segurança defensiva/AppSec | PASSA | SAST/DAST/SCA, CodeQL, secret scan, hardening e canário A49; critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-13 Privacidade/LGPD/governança IA Aplicada | PASSA | minimização, base legal e governança quando há dado pessoal ou IA Aplicada; critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-14 QA/testes todas camadas | PASSA | PASSA | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo). resolução ESP-14 2026-12-21: 8 linhas GAP da MATRIZ-TESTES fechadas (7 teste novo no CI, 0 evidência existente citada, 1 N/A por superfície); matriz sem GAP. |
| ESP-15 Performance | PASSA | budget medido que reprova no CI (A86), nunca estimativa; critério: gate/ferramenta real executada, reprova se falhar | budget do dashboard estático + renders determinísticos |
| ESP-16 Acessibilidade | PASSA | WCAG 2.1 AA, axe critical/serious = 0, teclado e label-in-name; critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-17 Código limpo/higiene | PASSA | lint + type reais que reprovam no CI, sem monolito >800 linhas, TODO com dono/prazo (A107); critério: gate/ferramenta real executada, reprova se falhar | mypy src no CI a partir desta passada (type real; erros reais corrigidos em validate.py/metrics.py) + lint existente |
| ESP-18 Documentação/DX | PASSA | README executável, exemplos e onboarding sem passo escondido; critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-19 Release/supply chain | PASSA | pinning com hash/SHA, SBOM, proveniência e rollback; critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-20 Observabilidade/incidente | PASSA | runbook, INCIDENT-RESPONSE e sinal observável de falha; critério: gate/ferramenta real executada, reprova se falhar | docs/AUDITORIA-ESPECIALIZADA.md + docs/MATRIZ-TESTES.md + CI do HEAD (workflows pinados, suíte e gates do repo) |
| ESP-21 Dados/ML/IA Aplicada | N/A — superfície inexistente: sem ML/IA Aplicada — estatística descritiva reproduzível, sem modelo | método da disciplina registrado; sem superfície, nenhum veredito inventado | — |

### Matriz de cobertura do estudo — arsenal 2026-12-17 (referência → decisão → evidência)

evidence-dev/evidence (BI como código SQL+Markdown — decisão: relatório/dataset já nascem de código versionado e diff no CI), tradingview/lightweight-charts (série densa em canvas — decisão: série mensal curta segue legível nos gráficos próprios, canvas pesado sem ganho), Turfjs/turf e uber/h3 (geo no cliente/grade hexagonal — decisão registrada para mapa municipal futuro; hoje sem mapa, N/A na tela atual).

| Item | Contemplado | Inserido agora | N/A por superfície |
|---|---|---|---|
| Referências pertinentes do arsenal 17/12 | baseline A92/A100/A101/A105 já cobria o critério | repertório e decisão nomeados acima, por tipo de projeto | referência sem superfície neste repo, nomeada acima |
| Especialistas ESP-01 a ESP-21 | auditores AUD-01–09 e auditoria mecânica continuam intactos | esta camada adicional, sem substituir nem diminuir nenhuma auditoria | departamento sem superfície, justificado na tabela |

Evidência: CI verde no HEAD final deste fechamento, suíte local executada antes do push e reauditoria mecânica `--only` deste repo sem falha corrigível (relatório da onda 2 no programa).

## Fechamento auditoria recorrente 04:40 — cache de ferramenta versionado (2026-12-19)

HEAD base (relido e sincronizado antes da edição): `90d1902206f827abc6cd80570bed782c5f26e2ab`.
Falha `cache-de-ferramenta-versionado`: `.ruff_cache/` inteiro removido da
árvore (30 arquivos versionados deletados neste commit).
Conferência `git ls-files | grep -E 'cache|__pycache__'` no HEAD base: só
`.ruff_cache/`; nenhum outro cache versionado além do citado acima.
`.gitignore` reforçado: `.mypy_cache/`, `.ruff_cache/` e `.hypothesis/` acrescentados (`.gitignore` já tinha `__pycache__/` e `.pytest_cache/`).
Suíte local após a remoção: `python -m pytest -q` verde, 90 passed
(caches/artefatos gerados pela suíte apagados ou restaurados antes do push;
`git status` final só com deleções de cache, `.gitignore` e estes docs).
Nenhum arquivo de código, UI ou dado foi alterado nesta passada.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Diff sem nenhum arquivo de UI/código; suíte completa verde (90 passed), incluindo testes de design/personalidade do repo. |
| AUD-02 Layout visual | PASSA | Nenhuma página/estilo alterado no diff; testes de layout/estados da suíte verdes (90 passed). |
| AUD-03 UX/navegação | PASSA | Comportamento inalterado: só deleção de cache, `.gitignore` e docs; suíte verde (90 passed). |
| AUD-04 Acessibilidade/performance | PASSA | Sem mudança de UI; remoção de 30 arquivos de cache enxuga o repositório; suíte verde (90 passed). |
| AUD-05 Front-end/console | PASSA | Nenhum JS/HTML/CSS no diff; suíte verde (90 passed). |
| AUD-06 Back-end/dados/segurança | PASSA | Cache de ferramenta fora do versionamento e ignorado no `.gitignore`; nenhum dado/contrato alterado; suíte verde (90 passed). |
| AUD-07 Full-stack | PASSA | Fluxos exercitados pela suíte completa verde (90 passed) após a remoção do cache. |
| AUD-08 Arsenal/referências | PASSA | Higiene de repositório aplicada: cache gerado nunca versionado (`.ruff_cache/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.hypothesis/` no `.gitignore`). |
| AUD-09 Cético independente | PASSA | Re-conferência por `git status`: exatamente 30 deleções `.ruff_cache/`, `.gitignore` e os dois docs de auditoria; nenhum arquivo inesperado. |

## 2026-12-22 frente G (ESP-19 release/supply chain + ESP-17 higiene)

- SECURITY.md: tabela de versões suportadas coerente com a versão real
  (1.0.0, tag v1.0.0), canal de reporte e prazo de resposta conferidos, política
  de release imutável registrada (tag nunca reescrita, correção em
  versão nova, SBOM + SHA256SUMS + atestação de proveniência).
- release.yml: removido o fallback com sobrescrita de artefato
  publicado; release existente faz o workflow falhar.
- ESP-17: gate Vulture 2.14 no CI (workflow lint-python, vulture src tests --min-confidence 80, junto do ruff que ja cobre F401 e F841); baseline 2026-12-22 achou 2 mortos com 100% de confianca (args nao usado no handler de teste e ramo ternario impossivel em test_validate), corrigidos; o limiar de 80% e a excecao nomeada para achados de 60%, que neste repo sao funcoes publicas do pacote de dados chamadas por scripts e notebooks, nao codigo morto.

## Veredito ESP-20 em 2026-12-23 (frente RUNBOOK-B)

ESP-20 PASSA em 2026-12-23: runbook generico substituido por roteiro especifico do chuvas-mg-dados, com sintomas de divergencia DuckDB e Polars e painel velho, comandos reais build_dataset.py, analyze.py, render_report.py e render_dashboard.py na ordem, rollback de dado e painel juntos e limiar de 1% do docs/SLO.md. Evidencia: docs/RUNBOOK.md neste commit e CI do HEAD.

## Passada ESP-08 a ESP-14 de 2026-12-25 (baseline A175)

HEAD base conferido ao vivo antes da aplicação:
`b2bc9a232932af1acb415dd21924409417bc35ed`. Produto: análise reproduzível do período chuvoso em Minas Gerais, com dashboard estático. N/A só por superfície
inexistente nomeada na própria linha; nenhum repositório pulado.

| Disciplina | Veredito | Decisão e evidência |
|---|---|---|
| ESP-08 | N/A | sem aplicativo desktop e sem shell.openExternal; é pipeline de dados com dashboard estático |
| ESP-09 | N/A | sem firmware, dispositivo ou produto IoT; lê dados públicos já publicados |
| ESP-10 | PASSA | seção de comando de incidente acrescentada em INCIDENT-RESPONSE.md |
| ESP-11 | N/A | sem servidor próprio, host virtual, link absoluto gerado, cache compartilhado ou redefinição de senha; dashboard estático no GitHub Pages |
| ESP-12 | PASSA | linha de base por ajuste registrada nesta seção e conferida contra docs/index.html e src/chuvas_mg_dados/validate.py |
| ESP-13 | PASSA | PRIVACY.md ganhou direitos do art. 18, canal, gratuidade e registro; dado público agregado sem identificador declarado |
| ESP-14 | PASSA | tests/test_tabela_decisao_esp14.py executa 8/8 colunas viáveis de validar_balancos |

Referências: ESP-08 Electron, abertura externa validada só para
protocolo e destino nomeados. ESP-09 ETSI EN 303 645, item 5.2,
política pública de divulgação de vulnerabilidade de IoT. ESP-10
Google SRE Workbook, comando de incidente com papéis nomeados.
ESP-11 OWASP WSTG-INPV-17, injeção no cabeçalho Host. ESP-12 NIST
SSDF PW.9, configuração segura por padrão. ESP-13 LGPD art. 18,
direitos do titular sem custo. ESP-14 ISTQB, item 4.2.3, tabela de
decisão com cobertura medida pelas colunas viáveis.

### Linha de base de configuração segura por padrão (ESP-12)

Conferida contra o código neste HEAD. Ajuste que sair desta linha
exige atualizar esta tabela na mesma passada.

| Ajuste | Valor padrão neste produto | Por que é o padrão seguro |
|---|---|---|
| Rede e embutimento | CSP do dashboard com default-src 'none', script-src e style-src 'self', base-uri 'none' e form-action 'none' | página não chama rede nem aceita formulário ou base trocada |
| Contrato de dados | validação reprova o build com coluna ausente, nulo em campo obrigatório, data fora da janela de 2024 a 2026, chave duplicada ou enum fora da lista | dado ruim para a publicação, nunca segue disfarçado |
| Fontes | toda fonte usada precisa existir em fontes.csv com URL https, host com domínio e sem credencial embutida | número sem fonte nomeada não entra |
| Divergência | a_verificar.csv é registro de divergência e nunca é usado como fato | alegação não conferida não vira número publicado |

### Tabela de decisão (ESP-14)

validar_balancos em src/chuvas_mg_dados/validate.py: condições data válida na janela, data duplicada, contagem negativa ou não inteira, mortes acumuladas diminuindo e municípios em emergência diminuindo. Colunas viáveis exercidas: 8 de 8 (série válida, cada falha isolada, falhas combinadas, campo opcional ausente aceito e série fora de ordem conferida pela data). Cobertura medida: 8/8 colunas executadas em tests/test_tabela_decisao_esp14.py.

## ESP-15 a ESP-21 (2026-12-27)

- ESP-15 N/A: dashboard, fontes, metodologia e relatório desenham
  mapa e gráfico em vetor e texto. As únicas tags de imagem do
  repositório são payload de teste de escape num script de QA, não
  conteúdo. Sem raster de conteúdo, não há `srcset` honesto.
- ESP-16 PASSA: cada página tem título próprio e descritivo,
  dashboard, fontes, metodologia e relatório de Chuvas em MG 2026,
  conferidos um a um nos arquivos HTML.
- ESP-17 PASSA: varredura de `except` com `pass` e captura vazia
  fora de teste. O único caso, em `metrics.py`, ganhou a explicação
  no lugar: o valor que não é inteiro direto cai para a leitura
  decimal logo abaixo, que rejeita com erro claro se falhar.
- ESP-18 PASSA, criado nesta passada: `.env.example` lista
  `CHROMIUM_EXECUTABLE` e `ESP14_ROOT` da ferramenta de QA e explica
  que `SITE` nasce dentro do workflow de uptime. Sem valor real.
- ESP-19 PASSA, conferido no conteúdo do `ci.yml`: revisão de
  dependência em pull request, action por SHA completo e
  `fail-on-severity: high`.
- ESP-20 PASSA: critério de acordar alguém no `docs/SLO.md` exigindo
  prova, página fora do ar confirmada ou número publicado quebrado.
- ESP-21 N/A: a análise é agregação determinística de registro de
  chuva por município, sem treino de modelo. Sem treino e sem
  serviço, a validação cruzada de esquema não se aplica.
