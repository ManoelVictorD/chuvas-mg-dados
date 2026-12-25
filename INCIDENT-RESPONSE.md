# Plano de resposta a incidente — chuvas-mg-dados

> Documento curto (baseline A26/A64): quem age, como conter, prazo, como
> comunicar e como registrar. Vale para vulnerabilidade no código, segredo
> vazado, dependência comprometida ou site fora do ar. Exercício tabletop
> simulado registrado em 13/12/2026 (fechamento da auditoria integral);
> próximo exercício trimestral até 2027-03-13.

## 1. Quem age

- **Responsável:** Manoel Victor Duarte (mantenedor do repositório).
- **Canal de reporte:** ver `SECURITY.md` (reporte privado; nunca issue
  pública para vulnerabilidade). Voz/vídeo/rosto não autenticam pedido
  sensível (deepfake — baseline A63): confirmar por canal conhecido.

## 2. Como conter (por tipo)

| Cenário | Contenção imediata |
|---|---|
| Segredo commitado | Revogar/rotacionar **antes** de apagar do histórico; verificar secret scanning + Gitleaks + TruffleHog |
| Dependência vulnerável/maliciosa | Fixar versão corrigida ou remover; match no CISA KEV = correção imediata (A60) |
| Action de CI comprometida | Voltar ao SHA anterior no `actions.lock`; revisar runs afetados; rotacionar segredos se houve exfiltração |
| Site/Pages comprometido ou fora do ar | Reverter o deploy (commit anterior), conferir CSP/security.txt e o console silencioso (A39) |
| Conta GitHub suspeita | Revogar tokens/sessões, revisar acessos e commits recentes, ativar passkey |

## 3. Prazos

- **Crítico (exploração ativa ou segredo vazado):** contenção em até 24 h.
- **Alto:** correção em até 7 dias. **Médio/baixo:** próximo ciclo, com
  registro no THREAT-MODEL.

## 4. Como comunicar

- Usuários: issue/Release notes no GitHub com o que houve, o que foi feito
  e o que cada um deve fazer. Se houver dado pessoal envolvido, avaliar
  comunicação à ANPD e aos titulares conforme a LGPD (ver THREAT-MODEL).

## 5. Como registrar

- Post-mortem curto (o que houve, causa raiz, correção, teste de regressão
  que impede a volta — A69, lição para a baseline) e THREAT-MODEL atualizado
  na mesma passada (baseline viva). MTTD/MTTR registrados quando houver
  incidente real ou simulado (A64).

## Comando de incidente (ESP-10, 2026-12-25)

O produto é número público com fonte: balanços da Defesa Civil de
Minas Gerais e acumulados do INMET viram dashboard e análise da
temporada chuvosa. Incidente aqui é publicar acumulado, óbito,
desalojado ou município errado, porque imprensa e morador podem
repetir o número como fato.

Detecção: workflow de uptime do Pages, conferência de frescor dos
dados, relato pelo canal do `SECURITY.md` e divergência apontada
por quem lê o relatório em `report/`. O sinal que declara é a
diferença confirmada entre o valor no dashboard e o balanço
oficial da mesma data, ou dado velho apresentado como atual sem
data visível. Um número errado de impacto humano já abre o
comando, sem esperar a próxima coleta.

Responsabilidades, em turnos separados de Manoel Victor Duarte:

- Comandante do incidente: decide entre corrigir no ar com nota
  de errata ou retirar o dashboard até a conferência fechar.
- Operações: corrige a coleta e a validação em
  `src/chuvas_mg_dados/validate.py`, roda `validar_balancos` e a
  suíte, regenera o dashboard e republica no Pages.
- Comunicação: publica errata visível dizendo o valor errado, o
  valor oficial, a fonte e o período afetado, para quem já citou
  poder corrigir também.

Não há dado pessoal para conter: é dado público agregado. A
reversão é voltar `data/` e `docs/` ao último estado conferido e
republicar, mantendo a errata no histórico em vez de fingir que o
erro não existiu.

O estado vive em nota datada única no repositório, com fato
confirmado na fonte oficial, decisão, próxima ação e hora da
próxima atualização. Fecha com dashboard ao vivo batendo com o
balanço oficial e validação verde no CI.
