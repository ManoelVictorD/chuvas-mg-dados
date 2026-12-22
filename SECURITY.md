# Política de segurança — chuvas-mg-dados

## Sobre este repositório

Análise pública e reproduzível de dados públicos (Defesa Civil MG,
INMET, CEMADEN, prefeituras). Não há back-end, não há conta de usuário,
não há dado pessoal, não há segredo e não há pagamento. O site
publicado (GitHub Pages) é 100% estático, sem analytics, sem cookies e
sem nenhuma requisição externa.

## Como reportar uma vulnerabilidade

**Não abra issue pública com detalhes da falha.** Use o reporte privado
de vulnerabilidades do GitHub:

https://github.com/ManoelVictorD/chuvas-mg-dados/security/advisories/new

Ou escreva para o mantenedor pelo canal do repositório
(https://github.com/ManoelVictorD/chuvas-mg-dados).

Prazo de resposta: até 7 dias para o primeiro retorno; correção de falha
crítica em até 24h após a confirmação. O reporte é tratado em privado
até a correção estar publicada.

## Plano de resposta a incidente

1. Confirmar o reporte em privado e reproduzir localmente.
2. Corrigir na mesma passada, com teste que prova a correção.
3. Publicar a correção e só então divulgar (advisory do GitHub).
4. Se um segredo vazar (não há segredo neste projeto), revogar primeiro,
   limpar o histórico depois — nessa ordem.

## O que o projeto faz com dados

- **Dados analisados:** só dados públicos, transcritos em `data/raw/`
  com fonte citada e data de acesso.
- **Dados coletados do visitante:** nenhum. O dashboard não usa
  analytics, não define cookies e não faz requisição externa.
- **Dados pessoais:** nenhum. As mortes são registradas por município e
  circunstância, como publicadas pela Defesa Civil — sem nome de vítima.

## Controles de segurança

- Gitleaks com histórico completo + trava A51 (a config nunca anula a
  detecção) e TruffleHog com verificação de validade, em CI.
- Auditoria de dependências (`pip-audit`) bloqueante e CodeQL
  (security-extended) com envio de SARIF.
- Dependency review em PRs, actions fixadas por SHA + `actions.lock`,
  auditoria de workflows com zizmor e Socket.dev.
- ZAP DAST semanal contra o site publicado; OSSF Scorecard.
- Dependabot alerts + security updates, secret scanning + push
  protection e reporte privado de vulnerabilidades habilitados.
- CSP via `<meta>` no site (sem `frame-ancestors`, que só vale por
  header) + frame-buster em JavaScript.
- Console do navegador totalmente silencioso (zero mensagens) —
  verificado por leitura real do console.
- Canary token de detecção (A49) registrado no README e no
  THREAT-MODEL.

## Escopo

Vulnerabilidades em escopo: o código deste repositório (`src/`,
`scripts/`, `docs/`, workflows de CI) e o site publicado. Fora de
escopo: o conteúdo dos dados das fontes oficiais (a correção é atualizar
a fonte citada, não o dado) e serviços de terceiros (GitHub, INMET,
CEMADEN, Defesa Civil).

## Versões suportadas

| Versão | Suporte de segurança |
|---|---|
| 1.0.x (atual: 1.0.0, tag v1.0.0) | Sim, correções de segurança |
| anteriores a 1.0 | Não |

## Release imutável

- Tag publicada nunca é movida, reescrita ou reutilizada. Correção sai
  sempre em versão nova, com incremento de patch no SemVer.
- Artefato de release nunca é substituído: o workflow de release falha
  se a release da tag já existir, sem sobrescrever arquivo publicado.
- Cada release publica SBOM SPDX, arquivo `SHA256SUMS` com o checksum
  SHA-256 dos artefatos e atestação de proveniência do build. Confira o
  checksum antes de usar qualquer artefato baixado.
