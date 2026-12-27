# SLO e recuperação: Chuvas em MG 2026: análise de dados

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Quando chamar uma pessoa (ESP-20, 2026-12-27)

Dashboard de chuva em Minas só merece acordar alguém com prova na
mão: página fora do ar confirmada em duas sondagens ou número
publicado visivelmente quebrado, como município sumindo do mapa ou
total que não fecha com a fonte. A urgência vem de quem usa o dado
para decidir rota e obra; a ação é voltar para a release anterior e
conferir a fonte antes de republicar; o impacto aparece para quem
lê. Atraso de uma coleta isolada, com o dado anterior rotulado, não
chama pessoa nenhuma.
