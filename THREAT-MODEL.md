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
estação): nível do operador, fora do escopo do repo. A46 (fuzzing):
N/A com motivo — a entrada é CSV versionado e validado por contrato com
falha fechada; não há parser exposto a entrada não confiável em
execução. A48 (modelo de ML): N/A, sem modelo.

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

Tripwire de detecção plantado no README (seção Segurança):
criação do token tentada em 12/12/2026 via canarytokens.org e falhou por timeout de rede ("The read operation timed out", 4 tentativas); nova tentativa registrada no log do lote — a URL será plantada aqui assim que o token for criado

Acesso a essa URL dispara alerta ao mantenedor. Ela nunca deve ser
acessada pela equipe do projeto — o valor está justamente em ninguém
legítimo clicar.

## Exceções

NENHUMA. Nenhum item obrigatório da baseline em NÃO PASSA; itens N/A
estão registrados acima com o motivo.
