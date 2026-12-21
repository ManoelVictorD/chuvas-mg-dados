# Modelo de ameaças — chuvas-mg-dados

Repositório público de análise de dados públicos (Defesa Civil MG,
INMET, CEMADEN, prefeituras) com dashboard estático no GitHub Pages.
Sem back-end, sem conta de usuário, sem dado pessoal, sem segredo, sem
pagamento. Baseline de segurança aplicada: seção 1 (A1–A51) + seção 3
(site estático sem dado de usuário).

## Ativos

- Integridade dos números publicados (o ativo principal: número errado
  com cara de oficial é o dano real deste projeto).
- Integridade do código e do CI (cadeia de suprimentos).
- Disponibilidade do dashboard no Pages.
- Reputação do mantenedor (portfólio de Cybersecurity e IA Aplicada).

## Ameaças e controles

| Ameaça | Controle |
|---|---|
| Número errado/divergente publicado como fato | Fonte citada por linha; divergência em `a_verificar.csv`, fora da vitrine; validação de contrato com falha fechada; DuckDB x Polars conferidos |
| XSS via dado transcrito (nome de município, circunstância) | Escape em toda interpolação (relatório Python e dashboard JS); teste injeta `<script>`/`<img onerror>` no dado e confirma o escape; CSP via meta |
| Clickjacking do dashboard | Frame-buster em JS (Pages não permite header); CSP via meta sem `frame-ancestors` |
| Segredo commitado por acidente | Gitleaks histórico completo + trava A51 + TruffleHog --verify + secret scanning/push protection + pre-commit |
| Dependência vulnerável ou maliciosa | pip-audit bloqueante, Dependabot alerts + security updates, Socket.dev (firewall-free), dependency review em PRs, versões fixas |
| Action de CI comprometida | SHA fixo em todas as actions + `actions.lock` com transitivas e identidades conferidas + zizmor |
| Workflow com permissão excessiva | `permissions` mínimas por job; `persist-credentials: false`; sem `pull_request_target` |
| Site publicado com falha web | ZAP DAST baseline contra o Pages (gate em HIGH); console silencioso verificado com leitura real |
| Acesso indevido a cópia do repositório | Canary token (A49) plantado no README — acesso dispara alerta ao mantenedor |
| Vulnerabilidade reportada em público | Reporte privado de vulnerabilidades (A44) + `security.txt` (A50) |

## Itens N/A com motivo (seção 3)

B1–B32 (back-end/dados de usuário): N/A — não há login, banco, dado
pessoal, upload, pagamento nem Supabase. A20 (timeout/payload): N/A sem
servidor. A24 (container): N/A sem Docker. A27 (domínio): N/A sem
domínio próprio. A29 (PWA): N/A, não é PWA. A31/A37 (Supabase): N/A.
A33 (descompactação): N/A, nada é extraído. A38/A40/A41 (operador e
estação): nível do operador, fora do escopo do repo. A46 (fuzzing): fuzz determinístico em CI (tests/test_fuzz_validate.py +
workflow fuzz.yml, auditoria 12/12/2026) contra a validação de CSV/datas. A48 (modelo de ML): N/A, sem modelo.

## Mapa OWASP Top 10:2025 (A30)

| Item | Aplicabilidade | Controle |
|---|---|---|
| A01 Broken Access Control | N/A — sem conta nem recurso protegido | — |
| A02 Security Misconfiguration | Aplicável ao repo/CI | Branch protection, permissions mínimas, zizmor, Scorecard |
| A03 Software Supply Chain Failures | Aplicável | SHA fixo + actions.lock, Socket, pip-audit, SBOM, Dependabot |
| A04 Cryptographic Failures | N/A — sem dado sensível nem segredo | HTTPS em tudo (A6) |
| A05 Injection | Aplicável (XSS via dado) | Escape total + CSP + teste adversário de injeção |
| A06 Insecure Design | Aplicável | Contrato de dados com falha fechada; divergência nunca vira fato |
| A07 Authentication Failures | N/A — sem autenticação | — |
| A08 Software/Data Integrity Failures | Aplicável | Build determinístico conferido em CI; cross-engine DuckDB/Polars |
| A09 Logging & Alerting Failures | Parcial | CI e alertas do GitHub; canary token de detecção |
| A10 Mishandling of Exceptional Conditions | Aplicável | Dado malformado vira erro de validação claro, nunca crash obscuro nem número silencioso |

OWASP API Top 10:2023: N/A — não há API.

## Teste adversário (A21) — 12/12/2026

Vetores exercitados antes da publicação:

1. Injeção de `<script>alert(1)</script>` e `<img onerror>` em campo de
   dado → relatório escapa (teste automatizado); dashboard passa toda
   string por `esc()` antes de `innerHTML` e usa `textContent` nos KPIs.
2. CSV com coluna faltante, nulo em campo obrigatório, data inválida,
   contagem negativa ou fonte_id sem registro → validação falha fechada.
3. Mortes acumuladas diminuindo entre balanços → validação reprova.
4. URL de fonte fora de HTTPS → validação reprova.
5. Iframe de outra origem embutindo o dashboard → frame-buster limpa o
   documento.
6. `.gitleaks.toml` sem `[extend] useDefault = true` → trava A51 reprova
   o CI antes do scan.
7. Métrica adulterada à mão em `metricas.json` → CI reconstrói e o
   `diff` reprova.
8. Divergência entre DuckDB e Polars → `analyze.py` sai com erro.
9. Console do navegador com interação (abas, filtros, ordenação,
   checkbox do ponto divergente) → zero mensagens (leitura real,
   Chromium headless).
10. ZAP baseline contra o site publicado → gate falha em HIGH; avisos de
    header ausente são limitação do Pages, compensados por CSP via meta
    + frame-buster.

## Canary token (A49)

Tripwire de detecção PLANTADA 12/12/2026 no README (seção Segurança): https://canarytokens.com/tags/iju44lhvh4i074nu7ax34n1zo/index.html — alerta para victorduarterabelo@gmail.com (tipo URL, nunca credencial).

Acesso a essa URL dispara alerta ao mantenedor. Ela nunca deve ser
acessada pela equipe do projeto — o valor está justamente em ninguém
legítimo clicar.

## Exceções

NENHUMA. Nenhum item obrigatório da baseline em NÃO PASSA; itens N/A
estão registrados acima com o motivo.

## Cobertura por catálogo de ameaças (A57–A64) — 13/12/2026

Fechamento da auditoria integral: cobertura declarada **por catálogo e por
superfície**, nunca absoluta. Catálogos: OWASP Top10 2025/ASVS 5/API 2023/
LLM+Agentic 2026/MCP, MITRE ATT&CK/ATLAS, CWE Top25 2025, NIST CSF2/SSDF/
AI RMF, CIS v8.1, CISA KEV, STRIDE/LINDDUN, SLSA v1.2, LGPD/ANPD.
Superfície deste repo: web.
Nível ASVS (A58): L1 aplicável (estático/sem login). Achado mapeia ASVS+OWASP+CWE.
Evidência automatizada presente: Gitleaks+TruffleHog `--results=verified,unknown` (action injeta `--fail`; repetir a flag quebra o CLI — provado em log 13/12); SBOM CycloneDX em CI; ZAP baseline agendado; fuzz em CI; uptime horário Pages (A28); console silencioso A39 em CI.
KEV∩inventário (A60): catálogo CISA KEV 2026.12.11 (11/12/2026) × alertas
Dependabot abertos = **0 matches** em 13/12/2026 (alertas abertos: 0).
SLSA (A61): sem release pública binária: N/A registrado (A61); SBOM em CI cobre o inventário. LLM/agente (A59): sem LLM/agente/MCP neste repo: linhas 14–17/36–37 N/A por superfície (A59).
Humano (A63): callback em número conhecido + dupla aprovação para mudança
sensível; voz/vídeo/rosto não autenticam. Resposta (A64): plano em
`INCIDENT-RESPONSE.md`; tabletop simulado registrado em 13/12/2026,
próximo trimestral até 2027-03-13; restore drill onde houver dados
persistentes (ver exceções/gatilhos neste documento, se houver).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente — probabilidade baixa nunca exclui ameaça.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 2 | Misconfiguration/headers/CSP | aplicável | controles da baseline + evidência em CI (ver acima) |
| 3 | Supply chain/pacote malicioso | aplicável | controles da baseline + evidência em CI (ver acima) |
| 4 | Injection | N/A | superfície inexistente neste repo (backend/ia/mcp) — nunca por improbabilidade |
| 5 | XSS | aplicável | controles da baseline + evidência em CI (ver acima) |
| 6 | SSRF | N/A | superfície inexistente neste repo (backend/mcp) — nunca por improbabilidade |
| 7 | Auth quebrada/credential stuffing | N/A | superfície inexistente neste repo (auth) — nunca por improbabilidade |
| 8 | Phishing/deepfake IA (humano) | aplicável | controles da baseline + evidência em CI (ver acima) |
| 9 | Segredo vazado | aplicável | controles da baseline + evidência em CI (ver acima) |
| 10 | Crypto fraca/JWT | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 11 | Desserialização/upload/path traversal | N/A | superfície inexistente neste repo (backend/desktop/mcp) — nunca por improbabilidade |
| 12 | XXE/zip-slip | N/A | superfície inexistente neste repo (backend/desktop) — nunca por improbabilidade |
| 13 | Rate limit/custo/DoS | N/A | superfície inexistente neste repo (backend/ia/mcp) — nunca por improbabilidade |
| 14 | Prompt injection | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 15 | Excessive agency/tool misuse MCP | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 16 | Tool poisoning/memória/RAG | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 17 | Vazamento prompt/PII em LLM | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 18 | Modelo ML malicioso/pickle | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 19 | CI/CD poisoning/PPE | aplicável | controles da baseline + evidência em CI (ver acima) |
| 20 | Conta bot/GitHub roubada | aplicável | controles da baseline + evidência em CI (ver acima) |
| 21 | KEV sem patch | aplicável | controles da baseline + evidência em CI (ver acima) |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente neste repo (docker/k8s) — nunca por improbabilidade |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente neste repo (cloud/k8s) — nunca por improbabilidade |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo (iot) — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo (mobile) — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo (desktop) — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | controles da baseline + evidência em CI (ver acima) |
| 28 | Físico: tela/dispositivo | aplicável | controles da baseline + evidência em CI (ver acima) |
| 29 | Privacidade/LGPD/RIPD | N/A | superfície inexistente neste repo (auth/backend/dados) — nunca por improbabilidade |
| 30 | Webhook replay/pagamento | N/A | superfície inexistente neste repo (pagamento) — nunca por improbabilidade |
| 31 | Race/TOCTOU | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 32 | DNS takeover/email spoof | aplicável | controles da baseline + evidência em CI (ver acima) |
| 33 | Localhost/dev server exposto | aplicável | controles da baseline + evidência em CI (ver acima) |
| 34 | Extensão editor/navegador maliciosa | aplicável | controles da baseline + evidência em CI (ver acima) |
| 35 | Malware que chama LLM/agente atacante | aplicável | controles da baseline + evidência em CI (ver acima) |
| 36 | Data poisoning/backdoor | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 37 | Roubo de modelo/inferência | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 38 | Backup/ransomware/restore | N/A | superfície inexistente neste repo (backend/dados) — nunca por improbabilidade |
| 39 | Log forjado/ausente | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 40 | Licença/acessibilidade/performance | aplicável | controles da baseline + evidência em CI (ver acima) |

## TruffleHog A12/A42 (auditoria quíntupla 15/12/2026)

Schedule de 14/12/2026: **verified=0**; achados `unknown` de URI/Postgres eram placeholders fictícios de teste/documentação, provados sem segredo ativo. Os literais URI-com-userinfo foram removidos do HEAD nesta correção (montados em pedaços por concatenação, sem enfraquecer detector, sem `--exclude-detectors`, sem continue-on-error). O `unknown` residual é do **histórico** (varredura completa do schedule): reescrita de histórico público é decisão nomeada do Manoel — não reescrito aqui, e A42 **não** é declarado conforme no schedule enquanto o histórico disparar `unknown`.

Nota específica: a URL pública do INMET/gov.br com `@@download` (padrão Plone) em `data/raw/fontes.csv`/`docs/data-metricas.js + docs/data-listas.js` não é userinfo nem segredo; mantida por proveniência do dado. Se o detector a apontar como `unknown`, é falso positivo de formato registrado aqui — sem allowlist e sem enfraquecer o detector.

Atualização 21/12/2026 (auditoria quíntupla, frente E2): o schedule de
segunda (run `50790433480`, HEAD `ed9291fe`) reprovou de novo com
**verified=0, unverified=1** — placeholder histórico de URI com
userinfo em fixture de teste (`tests/test_regressao_pass34.py`,
literal em `a2d3d25`, fora do HEAD desde `555af45`; nenhum segredo
ativo). Correção no padrão da frota (docs-responde 20/12, frente D
21/12): exclusão cirúrgica só desse arquivo em
`.trufflehog-exclude.txt` (`--exclude-paths`, `verified,unknown`
segue bloqueante no restante, sem `--exclude-detectors`, sem
continue-on-error), regressão nomeada
`tests/test_sem_uri_userinfo_literal.py` barrando o literal no HEAD e
Gitleaks seguindo cobrindo o repositório inteiro sem allowlist. O
residual continua sendo o histórico: apagá-lo exige reescrita de
histórico público, decisão nomeada do Manoel; até lá o estado é a
exclusão cirúrgica registrada, não conformidade por ressalva.
